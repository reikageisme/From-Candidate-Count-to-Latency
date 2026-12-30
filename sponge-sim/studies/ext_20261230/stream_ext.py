"""Thời hạn thực mở rộng, dùng chung cho Ryzen và Galaxy A36.
--mode seq   : như rt_confirm/stream.py. Đơn vị = ảnh × nhánh × backend × cap, 2 lần khởi động bỏ đi rồi đo liên tiếp.
--mode paced : camera giả lập. Khung thứ i đến lúc t0 + i·T. Bộ xử lý luôn lấy khung MỚI NHẤT; khung bị khung sau vượt qua coi là BỎ. Không có khung mới thì ngủ tới lúc khung kế đến.
               Mỗi khung được xử lý ghi lúc đến, bắt đầu, xong. Một dòng video = một nhánh × backend × cap, 100 ảnh, thứ tự dòng xáo mỗi vòng.
--model v8n     : YOLOv8n 320 px, PyTorch, đúng cấu hình các phiên Ryzen trước (không gộp lớp).
        v8n_ort : cùng trọng số, xuất ONNX, chạy bằng ONNX Runtime (cách triển khai thường gặp trên thiết bị ARM); mọi khâu sau forward giữ nguyên PyTorch / torchvision.
        v5s320  : YOLOv5s tham chiếu, 320 px, PyTorch.
Đồng hồ luôn tính từ khung RGB đã giải mã: co ảnh, forward, giải mã hộp, lọc ngưỡng, NMS."""
import argparse, gc, importlib.util, json, os, random, subprocess, sys, time, zlib
from pathlib import Path
SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('rtrun', SIM / 'studies/rt_deadline/run.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
ARMS = [('clean_a', 'clean', None), ('clean_b', 'clean', None), ('overload_img', 'attack', 'overload_img'), ('inject_max', 'inject', None)]
HEAD = dict(v8n=2100, v8n_ort=2100, v5s320=6300)            # số anchor của head ở 320 px = cận trên của số ứng viên


def load_model(cfg, w, threads):
    import torch
    from sponge_sim.cohorts import REPO
    M = rt.load_v8n(dict(clean_only=True, img_attacks_dir=None, methods=[]), w)
    weights = rt.sha256(REPO / 'yolov8n.pt')
    if cfg['model'] == 'v8n_ort':
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads, so.inter_op_num_threads = threads, 1
        so.add_session_config_entry('session.intra_op.allow_spinning', '0')     # luồng của ONNX Runtime không quay chờ, để không tranh lõi với NMS chạy ngay sau
        s = ort.InferenceSession(cfg['onnx'], so, providers=['CPUExecutionProvider'])
        name = s.get_inputs()[0].name
        M['predict'] = lambda image: torch.from_numpy(s.run(None, {name: image.numpy()})[0])
        w.write(dict(kind='onnx', sha256=rt.sha256(cfg['onnx']), onnxruntime=ort.__version__, threads=threads))
    elif cfg['model'] == 'v5s320':
        from sponge_sim import yolov5_ref as y5
        net, _ = y5.load()
        M['predict'], M['decode'], weights = (lambda image: net(image)[0]), (lambda r: y5.decode(r[0])), y5.WEIGHT_SHA256
    return M, weights


def worker(run_dir, cfg):
    from sponge_sim import hw
    cpus = hw.profiles(hw.cpu_topology())['P1_cpu2']
    readback = hw.pin(cpus)
    import numpy as np
    import torch
    torch.set_num_interop_threads(1)
    verify = hw.verify_pin(cpus, min_effective=.5)
    torch.set_num_threads(len(cpus))
    from sponge_sim import inject, provenance as pv, timing
    from sponge_sim.backends import BACKENDS
    from sponge_sim.cohorts import REPO
    w = timing.JsonlWriter(run_dir / 'raw.jsonl')
    w.write(dict(kind='pin', allowed=cpus, readback=readback, verify=verify, torch_threads=torch.get_num_threads(), platform=rt.platform_info(cpus), versions=dict(python=sys.version, torch=torch.__version__)))
    if not verify['passed']:
        raise SystemExit('verify ghim FAIL -> dừng')
    M, weights = load_model(cfg, w, len(cpus))
    ids = json.loads(Path(cfg['images']).read_text(encoding='utf-8'))['ids'][cfg['offset']:cfg['offset'] + cfg['n_images']]
    data, tau, head = REPO / 'outputs/datasets/coco_val2017_extended', cfg['tau'], HEAD[cfg['model']]
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    arms, index, injected = [x for x in ARMS if x[1] == 'clean'], None, None
    if not cfg['clean_only']:
        arms = ARMS[:]
        index = json.loads(Path(cfg['attacks_index']).read_text(encoding='utf-8'))
        if weights != index['weights_sha256']:
            raise SystemExit('trọng số khác lúc tạo nhiễu loạn')
        seed = 1100 + zlib.crc32(f'{head}|{head}|80|disjoint'.encode()) % 100000
        injected, meta = inject.make(head, 'disjoint', seed, anchors=head, tau=tau, nc=80)
        w.write(dict(kind='inject', n=head, geometry='disjoint', seed=seed, sha256=meta['sha256']))
    conds = [(b, c) for b in cfg['backends'] for c in ((None,) if cfg['clean_only'] else (None, 300))]
    if cfg['conds']:                                         # phiên kiểm ngưỡng cap (PREREG_CAP_20261230): từng cặp backend:cap
        conds = [(x.split(':')[0], int(x.split(':')[1])) for x in cfg['conds']]

    def pert_of(i):
        path = Path(cfg['attacks_dir']) / f'overload_img_{i}.npy'
        if rt.sha256(path) != index['items'][str(i)]['sha256']:
            raise SystemExit(f'SHA256 nhiễu loạn lệch index: ảnh {i}')
        return torch.from_numpy(np.load(path))

    def tensor_of(clean, kind, i):                          # nhánh sạch cũng là BẢN SAO cấp phát mới, như nhánh tấn công
        return (clean + (pert_of(i) if kind == 'attack' else torch.zeros_like(clean[0]))[None]).clamp(0, 1)

    def frame_fn(frame, image, override, b, cap, marks, info):
        def full():
            info['pre'] = M['pre'](frame)
            marks.append(time.perf_counter_ns())
            with torch.no_grad():
                r = M['predict'](image)
            marks.append(time.perf_counter_ns())
            d = M['decode'](r)
            marks.append(time.perf_counter_ns())
            act, _ = pv.tau_filter(d if override is None else override, tau, cap)
            marks.append(time.perf_counter_ns())
            out = b.run(b.prepare(act[:, :4], act[:, 4], act[:, 5], 80), .45)
            marks.append(time.perf_counter_ns())
            info['nms_input'], info['kept'] = len(act), len(out)
            return out
        return full

    stages = lambda t0, m: dict(pre_ns=m[0] - t0, fwd_ns=m[1] - m[0], dec_ns=m[2] - m[1], flt_ns=m[3] - m[2], nms_ns=m[4] - m[3])
    ref = lambda block: w.write(dict(kind='reference', block=block, **timing.drift(timing.reference_ms(), ref0), state=rt.machine_state(cpus), wall_utc=time.time()))
    timing.reference_ms()
    rng, ref0 = random.Random(cfg['order_seed']), timing.reference_ms()
    if cfg['mode'] == 'seq':
        for ii, i in enumerate(ids):
            if ii % 10 == 0:
                ref(ii // 10)
            frame, clean = M['open'](data / 'images' / names[i])
            prepared = {}
            for name, kind, _ in arms:
                image, override = tensor_of(clean, kind, i), injected if kind == 'inject' else None
                with torch.no_grad():
                    d = M['decode'](M['predict'](image)) if override is None else override
                prepared[name] = (image, override, {str(t): int((d[:, 4] > t).sum()) for t in (.01, .25)}, int(d[d[:, 4] > tau, 5].unique().numel()))
            units = [(x, c) for x in arms for c in conds]
            rng.shuffle(units)
            for u, ((name, kind, method), (be, cap)) in enumerate(units):
                image, override, n_by_tau, n_classes = prepared[name]
                for rep in range(-cfg['warmup'], cfg['repeats']):
                    marks, info = [], {}
                    f0 = rt.faults()
                    t = timing.timed(frame_fn(frame, image, override, BACKENDS[be], cap, marks, info))[0]
                    f1 = rt.faults()
                    if rep >= 0:
                        w.write(dict(kind='frame', image_id=i, arm=name, arm_kind=kind, method=method, seed=None, block=ii // 10, n_by_tau=n_by_tau, n_classes=n_classes, unit=u, rep=rep, backend=be, cap=cap,
                                     total_ns=t['ns'], **stages(t['t_start_ns'], marks), nms_input=info['nms_input'], kept=info['kept'], minflt=f1[0] - f0[0], majflt=f1[1] - f0[1], wall_utc=t['wall_utc']))
    else:
        T = int(cfg['period_ms'] * 1e6)
        paced_arms = [x for x in arms if x[0] != 'clean_b']
        for rnd in range(cfg['rounds']):
            ref(rnd)
            half = ids[(rnd % 2) * 100:(rnd % 2) * 100 + 100] if len(ids) >= 200 else ids
            order = half[:]
            rng.shuffle(order)
            opened = {i: M['open'](data / 'images' / names[i]) for i in order}
            units = [(x, c) for x in paced_arms for c in conds]
            rng.shuffle(units)
            for u, ((name, kind, method), (be, cap)) in enumerate(units):
                imgs = {i: tensor_of(opened[i][1], kind, i) for i in order}
                b, override, rows = BACKENDS[be], injected if kind == 'inject' else None, []
                for i in order[:3]:                          # khởi động, không ghi
                    frame_fn(opened[i][0], imgs[i], override, b, cap, [], {})()
                gc.collect()
                gc.disable()
                t0, cur = time.perf_counter_ns() + T, -1
                while True:
                    k = (time.perf_counter_ns() - t0) // T
                    if k <= cur:
                        k = cur + 1
                        if k >= len(order):
                            break
                        while (left := t0 + k * T - time.perf_counter_ns()) > 0:
                            time.sleep(left / 1e9)
                    if k >= len(order):
                        break
                    cur, marks, info, i = k, [], {}, order[k]
                    fn = frame_fn(opened[i][0], imgs[i], override, b, cap, marks, info)
                    s = time.perf_counter_ns()
                    fn()
                    e = time.perf_counter_ns()
                    rows.append(dict(kind='paced', round=rnd, unit=u, frame=k, image_id=i, arm=name, arm_kind=kind, method=method, backend=be, cap=cap, period_ns=T, arrival_ns=k * T, start_ns=s - t0, end_ns=e - t0,
                                     **stages(s, marks), nms_input=info['nms_input'], kept=info['kept']))
                gc.enable()
                for r in rows:
                    w.write(r)
                w.write(dict(kind='stream_end', round=rnd, unit=u, arm=name, arm_kind=kind, backend=be, cap=cap, arrived=len(order), processed=len(rows), wall_utc=time.time()))
    ref('end')
    w.write(dict(kind='pin_end', verify=hw.verify_pin(cpus, min_effective=.5)))
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--mode', choices=['seq', 'paced'], required=True)
    ap.add_argument('--model', choices=list(HEAD), required=True)
    ap.add_argument('--onnx')
    ap.add_argument('--attacks-dir')
    ap.add_argument('--attacks-index')
    ap.add_argument('--clean-only', action='store_true')
    ap.add_argument('--images', default=str(SIM / 'studies/rt_confirm/images_confirm.json'))
    ap.add_argument('--backends', nargs='+', default=['torch_pure', 'tv_nms', 'tv_batched', 'ultra_native'])
    ap.add_argument('--conds', nargs='+')
    ap.add_argument('--order-seed', type=int, required=True)
    ap.add_argument('--offset', type=int, default=0)
    ap.add_argument('--n-images', type=int, default=200)
    ap.add_argument('--repeats', type=int, default=5)
    ap.add_argument('--rounds', type=int, default=10)
    ap.add_argument('--period-ms', type=float, default=1000 / 30)
    ap.add_argument('--worker', action='store_true')
    a = ap.parse_args()
    if not a.clean_only and not (a.attacks_dir and a.attacks_index):
        ap.error('cần --attacks-dir và --attacks-index, hoặc --clean-only')
    cfg = dict(experiment='EXT_STREAM', tau=.25, iou=.45, warmup=2, **{k: v for k, v in vars(a).items() if k not in ('run_dir', 'worker')})
    run_dir = Path(a.run_dir)
    if a.worker:
        return worker(run_dir, cfg)
    run_dir.mkdir(parents=True, exist_ok=False)
    from sponge_sim import manifest
    manifest.write(run_dir / 'manifest.json', manifest.build(cfg))
    t0 = time.time()
    subprocess.run([sys.executable, '-X', 'utf8', '-B', __file__, *sys.argv[1:], '--worker'], check=True)
    print(f'[EXT] DONE sau {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
