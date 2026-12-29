"""Phiên thời hạn thực thử nhỏ trên Galaxy A36 (proot Ubuntu trên Termux). Dòng khung liền mạch như studies/rt_confirm/stream.py.
Khác: mô hình gộp Conv+BatchNorm và chạy channels_last (nhanh hơn trên chip này: 1 lõi lớn 152 -> 126 ms, khung sạch); hai backend; đo theo đợt 5 ảnh, nghỉ giữa đợt; ghi xung và nhiệt độ trước mỗi đơn vị;
dừng khi có vùng nhiệt CPU từ 70 °C hoặc pin từ 40 °C (ngưỡng của PREREG_E5_phone), nghỉ tới dưới 55 / 38 °C, ba lần liên tiếp thì kết thúc phiên.
  hiệu chuẩn: --clean-only --offset 50 --n-images 20     đo: --attacks-dir D --attacks-index I --n-images 50"""
import argparse, importlib.util, json, os, random, re, subprocess, sys, time, zlib
from pathlib import Path
SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('rtrun', SIM / 'studies/rt_deadline/run.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
BLOCK, REST_S, BACKENDS_USED = 5, 45, ('torch_pure', 'tv_nms')


def temps():
    """°C theo vùng: các vùng CPU và pin. Vùng không đọc được thì bỏ, không thay bằng số."""
    t = {}
    for z in Path('/sys/class/thermal').glob('thermal_zone*'):
        name, v = rt._read(z / 'type') or '', rt._read(z / 'temp')
        if v and (re.fullmatch(r'cpu-\d-\d|cpuss-\d', name) or name == 'battery'):
            t[name] = int(v) / 1000
    return t


def hot(t, cpu, bat):
    return max((v for k, v in t.items() if k != 'battery'), default=0) >= cpu or t.get('battery', 0) >= bat


def worker(run_dir, cfg):
    from sponge_sim import hw
    cpus = hw.profiles(hw.cpu_topology())['P1_cpu2']
    readback = hw.pin(cpus)
    import numpy as np
    import torch
    torch.set_num_interop_threads(1)
    verify = hw.verify_pin(cpus, min_effective=.5)
    torch.set_num_threads(len(cpus))
    from ultralytics import YOLO
    from sponge_sim import inject, provenance as pv, timing
    from sponge_sim.backends import BACKENDS
    from sponge_sim.cohorts import REPO
    w = timing.JsonlWriter(run_dir / 'raw.jsonl')
    cg = rt._read('/proc/self/cgroup')
    w.write(dict(kind='pin', allowed=cpus, readback=readback, verify=verify, torch_threads=torch.get_num_threads(), platform=rt.platform_info(cpus), cgroup=cg, temps=temps(),
                 weights_sha256=rt.sha256(REPO / 'yolov8n.pt'), versions=dict(python=sys.version, torch=torch.__version__)))
    if not verify['passed']:
        raise SystemExit('verify ghim FAIL -> dừng')
    M = rt.load_v8n(dict(clean_only=True, img_attacks_dir=None, methods=[]), w)
    model = YOLO(str(REPO / 'yolov8n.pt')).model.eval().float().fuse().to(memory_format=torch.channels_last)
    model.requires_grad_(False)

    def predict(image):
        r = model(image.contiguous(memory_format=torch.channels_last))
        return r[0] if isinstance(r, (tuple, list)) else r
    ids = rt.image_ids(cfg['n_images'], cfg['offset'])
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    arms, index, injected = [('clean_a', 'clean', None), ('clean_b', 'clean', None)], None, None
    if not cfg['clean_only']:
        arms += [('overload_img', 'attack', 'overload_img'), ('inject_max', 'inject', None)]
        index = json.loads(Path(cfg['attacks_index']).read_text(encoding='utf-8'))
        if rt.sha256(REPO / 'yolov8n.pt') != index['weights_sha256']:
            raise SystemExit('trọng số khác lúc tạo nhiễu loạn')
        seed = 1100 + zlib.crc32(b'2100|2100|80|disjoint') % 100000
        injected, meta = inject.make(2100, 'disjoint', seed, anchors=2100, tau=.25, nc=80)
        w.write(dict(kind='inject', n=2100, seed=seed, sha256=meta['sha256']))
    conds = [(b, c) for b in BACKENDS_USED for c in ((None,) if cfg['clean_only'] else (None, 300))]
    freq = lambda: {c: rt._read(f'/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq') for c in cpus}
    stops = 0

    def guard():
        nonlocal stops
        t = temps()
        if not hot(t, 70, 40):
            stops = 0
            return
        stops += 1
        w.write(dict(kind='thermal_stop', temps=t, consecutive=stops, wall_utc=time.time()))
        if stops >= 3:
            raise SystemExit('quá nóng ba lần liên tiếp: kết thúc phiên')
        while hot(temps(), 55, 38):
            time.sleep(5)
    timing.reference_ms()
    rng, ref0 = random.Random(cfg['order_seed']), timing.reference_ms()
    for ii, image_id in enumerate(ids):
        block = ii // BLOCK
        if ii % BLOCK == 0:
            if ii:
                w.write(dict(kind='reference', where='cuối đợt', block=block - 1, **timing.drift(timing.reference_ms(), ref0), temps=temps(), freq=freq(), wall_utc=time.time()))
                time.sleep(cfg['rest_s'])
                timing.reference_ms()                                              # làm ấm lại xung sau lúc nghỉ, bỏ số này
            w.write(dict(kind='reference', where='đầu đợt', block=block, **timing.drift(timing.reference_ms(), ref0), temps=temps(), freq=freq(), wall_utc=time.time()))
        frame, clean = M['open'](data / 'images' / names[image_id])
        zero, prepared, pert = torch.zeros_like(clean[0]), {}, None
        if index:
            path = Path(cfg['attacks_dir']) / f'overload_img_{image_id}.npy'
            if rt.sha256(path) != index['items'][str(image_id)]['sha256']:
                raise SystemExit(f'SHA256 nhiễu loạn lệch: ảnh {image_id}')
            pert = torch.from_numpy(np.load(path))
        for name, kind, _ in arms:
            image, override = (clean + (pert if kind == 'attack' else zero)[None]).clamp(0, 1), injected if kind == 'inject' else None
            with torch.no_grad():
                d = M['decode'](predict(image)) if override is None else override
            prepared[name] = (image, override, {str(t): int((d[:, 4] > t).sum()) for t in (.01, .25)}, int(d[d[:, 4] > .25, 5].unique().numel()))
        units = [(a, c) for a in arms for c in conds]
        rng.shuffle(units)
        for u, ((name, kind, method), (be, cap)) in enumerate(units):
            guard()
            image, override, n_by_tau, n_classes = prepared[name]
            b, f_before = BACKENDS[be], freq()
            for rep in range(-1, cfg['repeats']):
                marks, info = [], {}

                def full():
                    M['pre'](frame)
                    marks.append(time.perf_counter_ns())
                    with torch.no_grad():
                        r = predict(image)
                    marks.append(time.perf_counter_ns())
                    d = M['decode'](r)
                    marks.append(time.perf_counter_ns())
                    act, _ = pv.tau_filter(d if override is None else override, .25, cap)
                    marks.append(time.perf_counter_ns())
                    out = b.run(b.prepare(act[:, :4], act[:, 4], act[:, 5], 80), .45)
                    marks.append(time.perf_counter_ns())
                    info['n'] = len(act)
                    return out
                f0 = rt.faults()
                t = timing.timed(full)[0]
                f1 = rt.faults()
                if rep < 0:
                    continue
                e = [t['t_start_ns']] + marks
                w.write(dict(kind='frame', image_id=image_id, arm=name, arm_kind=kind, method=method, seed=None, block=block, n_by_tau=n_by_tau, n_classes=n_classes, unit=u, rep=rep, backend=be, cap=cap,
                             total_ns=t['ns'], pre_ns=e[1] - e[0], fwd_ns=e[2] - e[1], dec_ns=e[3] - e[2], flt_ns=e[4] - e[3], nms_ns=e[5] - e[4], nms_input=info['n'], kept=len(t['result']),
                             minflt=f1[0] - f0[0], majflt=f1[1] - f0[1], freq_before=f_before, wall_utc=t['wall_utc']))
    w.write(dict(kind='reference', where='cuối đợt', block=(len(ids) - 1) // BLOCK, **timing.drift(timing.reference_ms(), ref0), temps=temps(), freq=freq(), wall_utc=time.time()))
    w.write(dict(kind='pin_end', verify=hw.verify_pin(cpus, min_effective=.5), cgroup=rt._read('/proc/self/cgroup'), readback=sorted(os.sched_getaffinity(0))))
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--clean-only', action='store_true')
    ap.add_argument('--offset', type=int, default=0)
    ap.add_argument('--n-images', type=int, required=True)
    ap.add_argument('--repeats', type=int, default=5)
    ap.add_argument('--rest-s', type=float, default=REST_S)
    ap.add_argument('--order-seed', type=int, default=16001)
    ap.add_argument('--attacks-dir')
    ap.add_argument('--attacks-index')
    ap.add_argument('--worker', action='store_true')
    a = ap.parse_args()
    if a.clean_only == bool(a.attacks_dir):
        ap.error('chọn đúng một: --clean-only hoặc --attacks-dir')
    run_dir = Path(a.run_dir)
    if a.worker:
        return worker(run_dir, vars(a))
    run_dir.mkdir(parents=True, exist_ok=False)
    (run_dir / 'config.json').write_text(json.dumps(dict(vars(a), block=BLOCK, code_sha256={str(p.relative_to(SIM)): rt.sha256(p) for d in ('src', 'studies/rt_a36', 'studies/rt_deadline') for p in sorted((SIM / d).rglob('*.py'))}), indent=1), encoding='utf-8')
    t0 = time.time()
    subprocess.run([sys.executable, '-X', 'utf8', '-B', __file__, *sys.argv[1:], '--worker'], check=True)
    print(f'[A36] DONE sau {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
