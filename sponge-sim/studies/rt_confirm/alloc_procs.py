"""Phiên xác nhận, phần 2: hiệu ứng cấp phát bộ nhớ có ổn định giữa các TIẾN TRÌNH không? YOLOv5s 640 px, 1 lõi, torchvision nms, không cap.
Mỗi lần gọi script = một tiến trình độc lập với thứ tự nhánh riêng (--order-seed). Biến glibc do script phiên đặt (mặc định hay cố định); ở đây chỉ ghi lại.
Phép đo trong đồng hồ như rt_deadline/run.py (allocv5). Nhánh: clean_a/b (bản sao), reuse_a/b (dùng lại tensor), Overload và Phantom seed 0, 1."""
import argparse, importlib.util, json, os, random, sys, time
from pathlib import Path
SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('rtrun', SIM / 'studies/rt_deadline/run.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
ARMS = [('clean_a', 'clean', None, None), ('clean_b', 'clean', None, None), ('reuse_a', 'clean_reuse', None, None), ('reuse_b', 'clean_reuse', None, None)] + \
       [(m, 'attack', m, s) for m in ('overload', 'phantom_sponges') for s in (0, 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--order-seed', type=int, required=True)
    ap.add_argument('--repeats', type=int, default=4)
    ap.add_argument('--n-images', type=int, default=10)
    a = ap.parse_args()
    from sponge_sim import hw
    cpus = hw.profiles(hw.cpu_topology())['P1_cpu2']
    hw.pin(cpus)
    import torch
    torch.set_num_interop_threads(1)
    torch.set_num_threads(len(cpus))
    from sponge_sim import provenance as pv, timing
    from sponge_sim.backends import BACKENDS
    from sponge_sim.cohorts import REPO
    if Path(a.out).exists():
        raise SystemExit('không ghi đè')
    w = timing.JsonlWriter(Path(a.out))
    w.write(dict(kind='pin', cpus=cpus, torch_threads=torch.get_num_threads(), platform=rt.platform_info(cpus), order_seed=a.order_seed, repeats=a.repeats))
    M = rt.load_v5s(dict(rt.CONFIG, seeds=[0, 1]), w)
    b = BACKENDS['tv_nms']
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    rng, ref0 = random.Random(a.order_seed), timing.reference_ms()
    for image_id in rt.image_ids(50)[::5][:a.n_images]:
        _, clean = M['open'](data / 'images' / names[image_id])
        zero, units = torch.zeros_like(clean[0]), ARMS[:]
        rng.shuffle(units)
        for name, kind, m, s in units:
            image = clean if kind == 'clean_reuse' else (clean + (M['pert'][(m, s)] if kind == 'attack' else zero)[None]).clamp(0, 1)
            for rep in range(-2, a.repeats):
                marks, info = [], {}

                def full():
                    marks.append(time.perf_counter_ns())
                    with torch.no_grad():
                        r = M['predict'](image)
                    marks.append(time.perf_counter_ns())
                    d = M['decode'](r)
                    marks.append(time.perf_counter_ns())
                    act, _ = pv.tau_filter(d, .25, None)
                    marks.append(time.perf_counter_ns())
                    out = b.run(b.prepare(act[:, :4], act[:, 4], act[:, 5], 80), .45)
                    marks.append(time.perf_counter_ns())
                    info['n'] = len(act)
                    return out
                f0 = rt.faults()
                t = timing.timed(full)[0]
                f1 = rt.faults()
                if rep >= 0:
                    w.write(dict(kind='frame', image_id=image_id, arm=name, arm_kind=kind, method=m, seed=s, rep=rep, total_ns=t['ns'], fwd_ns=marks[1] - marks[0], dec_ns=marks[2] - marks[1],
                                 flt_ns=marks[3] - marks[2], nms_ns=marks[4] - marks[3], nms_input=info['n'], minflt=f1[0] - f0[0], wall_utc=t['wall_utc']))
    w.write(dict(kind='reference', block='end', **timing.drift(timing.reference_ms(), ref0)))
    w.write(dict(kind='done'))
    w.close()


if __name__ == '__main__':
    main()
