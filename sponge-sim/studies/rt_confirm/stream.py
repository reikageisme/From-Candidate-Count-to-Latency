"""Phiên xác nhận, phần 1: thời hạn thực khi mỗi cấu hình chạy thành DÒNG KHUNG liền mạch (YOLOv8n 320 px).

Khác studies/rt_deadline/run.py (file đó không sửa; dùng lại hàm nạp mô hình và đúng phép tính trong đồng hồ của nó):
  1. Đơn vị = ảnh × nhánh × backend × cap; các lần lặp của một đơn vị chạy LIÊN TIẾP (2 lần khởi động bỏ đi). Khung liền trước vì vậy luôn cùng loại NMS, như một pipeline thật
     đang bị tấn công. Ở phiên full-01 các backend xen kẽ nên khung liền trước là của backend khác (22/23 khung chậm không do NMS đứng sau một NMS dài).
  2. 200 ảnh mới (images_confirm.json). Bốn nhánh: clean_a, clean_b, overload_img (riêng từng ảnh), inject_max (2100 ứng viên rời nhau). Không đo lại hai nhiễu loạn chung.
Thứ tự đơn vị trong mỗi ảnh xáo ngẫu nhiên theo --order-seed (mỗi lượt một hạt giống)."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import subprocess
import sys
import time
import zlib
from pathlib import Path

SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('rtrun', SIM / 'studies/rt_deadline/run.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
ARMS = [('clean_a', 'clean', None), ('clean_b', 'clean', None), ('overload_img', 'attack', 'overload_img'), ('inject_max', 'inject', None)]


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
    w.write(dict(kind='pin', allowed=cpus, readback=readback, verify=verify, torch_threads=torch.get_num_threads(), platform=rt.platform_info(cpus), state=rt.machine_state(cpus)))
    if not verify['passed']:
        raise SystemExit('verify ghim FAIL -> dừng')
    M = rt.load_v8n(dict(clean_only=True, img_attacks_dir=None, methods=[]), w)
    ids = json.loads(Path(cfg['images']).read_text(encoding='utf-8'))['ids'][:cfg['n_images']]
    index = json.loads(Path(cfg['attacks_index']).read_text(encoding='utf-8'))
    if rt.sha256(REPO / 'yolov8n.pt') != index['weights_sha256']:
        raise SystemExit('trọng số yolov8n.pt khác lúc tạo nhiễu loạn')
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    seed = 1100 + zlib.crc32(b'2100|2100|80|disjoint') % 100000                          # đúng bộ 2100 hộp của full-01
    injected, meta = inject.make(2100, 'disjoint', seed, anchors=2100, tau=cfg['tau'], nc=80)
    w.write(dict(kind='inject', n=2100, geometry='disjoint', seed=seed, sha256=meta['sha256']))
    conds = [(b, c) for b in rt.CONFIG['backends'] for c in (None, 300)]
    rng, ref0 = random.Random(cfg['order_seed']), timing.reference_ms()
    for ii, image_id in enumerate(ids):
        block = ii // 10
        if ii % 10 == 0:
            w.write(dict(kind='reference', block=block, **timing.drift(timing.reference_ms(), ref0), state=rt.machine_state(cpus), wall_utc=time.time()))
        path = Path(cfg['attacks_dir']) / f'overload_img_{image_id}.npy'
        if rt.sha256(path) != index['items'][str(image_id)]['sha256']:
            raise SystemExit(f'SHA256 nhiễu loạn lệch index: ảnh {image_id}')
        pert = torch.from_numpy(np.load(path))
        frame, clean = M['open'](data / 'images' / names[image_id])
        zero, prepared = torch.zeros_like(clean[0]), {}
        for name, kind, _ in ARMS:
            image = (clean + (pert if kind == 'attack' else zero)[None]).clamp(0, 1)
            override = injected if kind == 'inject' else None
            with torch.no_grad():
                d = M['decode'](M['predict'](image)) if override is None else override
            prepared[name] = (image, override, {str(t): int((d[:, 4] > t).sum()) for t in (.01, .25)}, int(d[d[:, 4] > cfg['tau'], 5].unique().numel()))
        units = [(a, c) for a in ARMS for c in conds]
        rng.shuffle(units)
        for u, ((name, kind, method), (be, cap)) in enumerate(units):
            image, override, n_by_tau, n_classes = prepared[name]
            b = BACKENDS[be]
            for rep in range(-cfg['warmup'], cfg['repeats']):
                marks, info = [], {}

                def full():                                                              # đúng thứ tự và mốc thời gian của rt_deadline/run.py
                    info['pre'] = M['pre'](frame)
                    marks.append(time.perf_counter_ns())
                    with torch.no_grad():
                        r = M['predict'](image)
                    marks.append(time.perf_counter_ns())
                    d = M['decode'](r)
                    marks.append(time.perf_counter_ns())
                    act, _ = pv.tau_filter(d if override is None else override, cfg['tau'], cap)
                    marks.append(time.perf_counter_ns())
                    out = b.run(b.prepare(act[:, :4], act[:, 4], act[:, 5], 80), .45)
                    marks.append(time.perf_counter_ns())
                    info['nms_input'] = len(act)
                    return out
                f0 = rt.faults()
                t = timing.timed(full)[0]
                f1 = rt.faults()
                if rep < 0:
                    continue
                e = [t['t_start_ns']] + marks
                w.write(dict(kind='frame', image_id=image_id, arm=name, arm_kind=kind, method=method, seed=None, block=block, n_by_tau=n_by_tau, n_classes=n_classes, unit=u, rep=rep,
                             backend=be, cap=cap, total_ns=t['ns'], pre_ns=e[1] - e[0], fwd_ns=e[2] - e[1], dec_ns=e[3] - e[2], flt_ns=e[4] - e[3], nms_ns=e[5] - e[4],
                             nms_input=info['nms_input'], kept=len(t['result']), minflt=f1[0] - f0[0], majflt=f1[1] - f0[1], wall_utc=t['wall_utc']))
    w.write(dict(kind='reference', block='end', **timing.drift(timing.reference_ms(), ref0), state=rt.machine_state(cpus), wall_utc=time.time()))
    w.write(dict(kind='pin_end', verify=hw.verify_pin(cpus, min_effective=.5)))
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--attacks-dir', required=True)
    ap.add_argument('--attacks-index', required=True)
    ap.add_argument('--images', default=str(Path(__file__).with_name('images_confirm.json')))
    ap.add_argument('--order-seed', type=int, required=True)
    ap.add_argument('--n-images', type=int, default=200)
    ap.add_argument('--repeats', type=int, default=5)
    ap.add_argument('--worker', action='store_true')
    a = ap.parse_args()
    cfg = dict(experiment='RT_CONFIRM_STREAM', tau=.25, iou=.45, warmup=2, repeats=a.repeats, n_images=a.n_images, order_seed=a.order_seed, images=a.images, attacks_dir=a.attacks_dir, attacks_index=a.attacks_index)
    run_dir = Path(a.run_dir)
    if a.worker:
        return worker(run_dir, cfg)
    run_dir.mkdir(parents=True, exist_ok=False)
    from sponge_sim import manifest
    manifest.write(run_dir / 'manifest.json', manifest.build(cfg))
    t0 = time.time()
    subprocess.run([sys.executable, '-X', 'utf8', '-B', __file__, *sys.argv[1:], '--worker'], check=True)
    print(f'[STREAM] DONE sau {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
