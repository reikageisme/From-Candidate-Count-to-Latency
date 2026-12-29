"""Phiên thời hạn thực (29/12/2026): độ trễ từng khung, sạch so với tấn công, ở cấu hình KỊP HẠN khi sạch.

Nguồn: cấu trúc worker/khối/mốc thời gian lồng theo `studies/e10r_reference_rerun/run.py` (E10-C); file đó KHÔNG sửa. Khác biệt chính:
  1. Hai cấu hình: v8n320 (YOLOv8n, 320 px, nhiễu loạn của gen_attacks.py) và v5s640 (YOLOv5s, 640 px, nhiễu loạn E10 đã lưu).
  2. Có đủ 4 backend, cả vòng lặp PyTorch, và top-k (không cap / 300) XEN KẼ trong cùng đơn vị đo.
  3. v8n320: bấm giờ từ khung RGB đã giải mã (co ảnh -> tensor -> forward -> giải mã -> lọc tau/top-k -> NMS). Khâu co ảnh chạy thật trong
     đồng hồ; tensor đưa vào mạng là tensor đã dựng sẵn của nhánh (sạch hoặc bị cộng nhiễu), vì nhiễu cộng ở 320 px. Ghi pre_ns riêng.
     v5s640: bấm giờ từ tensor đã dựng (như E10), pre_ns = 0.
  4. Nhánh sạch mặc định dựng bằng ĐÚNG phép tính của nhánh tấn công với nhiễu bằng 0: (clean + 0).clamp(0, 1), nên cấp phát bộ nhớ như nhau.
     --alloc-arms thêm hai nhánh sạch kiểu cũ (dùng lại tensor) trong cùng phiên.
  5. Nhánh inject_max (v8n320): thay đầu ra giải mã bằng 2100 ứng viên rời nhau (mọi anchor của head 320 px) = cận trên theo số ứng viên.
  6. Mỗi điểm tham chiếu ghi thêm nhiệt độ, xung và trạng thái throttle nếu máy đọc được (Pi 5); manifest ghi kích thước trang bộ nhớ.
  7. --clean-only --image-offset 50: chỉ hai nhánh sạch trên 50 ảnh KHÁC tập đo, để chốt thời hạn trước khi thấy tấn công (choose_deadline.py).
  8. --img-attacks-dir (PHƯƠNG ÁN, chỉ khi PREREG chọn): thêm nhánh overload_img, mỗi ảnh đo có nhiễu loạn riêng (gen_attacks.py --per-image).
Một dòng raw = một khung (kind='frame'). Thời hạn KHÔNG nằm trong runner: phân tích tính từ total_ns.
Biến glibc do script phiên đặt (cố định hay mặc định), runner chỉ ghi lại giá trị đang có.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import resource
import shutil
import subprocess
import sys
import time
import zlib
from pathlib import Path

SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
HERE = Path(__file__).resolve().parent

CONFIG = dict(experiment='RT', profile='P1_cpu2', min_effective=0.5, n_images=50, seeds=[0, 1, 2, 3, 4],
              methods=['overload', 'phantom_sponges'], tau=.25, iou=.45, nc=80, backends=['torch_pure', 'tv_nms', 'tv_batched', 'ultra_native'],
              caps=[None, 300], warmup=3, repeats=20, order_seed=12901, latin_seed=12902, images_per_block=5, inject_seed_base=1100)
SMOKE = dict(n_images=2, repeats=2, warmup=1)
MALLOC_VARS = ('MALLOC_MMAP_THRESHOLD_', 'MALLOC_TRIM_THRESHOLD_')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def image_ids(n, offset=0):
    spec = importlib.util.spec_from_file_location('e5run', SIM / 'studies' / 'e5_protocol' / 'run.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ids = mod.IMAGE_IDS[offset:offset + n]
    if len(ids) != n:
        raise SystemExit(f'chỉ có {len(ids)} ảnh từ vị trí {offset}, cần {n}')
    return ids


def faults():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_minflt, r.ru_majflt


def _read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def machine_state(cpus):
    """Chỉ đọc. Giá trị None = máy không có hoặc không cho đọc, không phải 0."""
    temps = {(_read(z / 'type') or z.name): _read(z / 'temp') for z in sorted(Path('/sys/class/thermal').glob('thermal_zone*'))}
    state = dict(temp_milli_c=temps, freq_khz={c: _read(f'/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq') for c in cpus})
    if shutil.which('vcgencmd'):                      # Raspberry Pi: 0x0 = không thiếu áp, không throttle từ lúc bật máy
        state['vcgencmd_throttled'] = subprocess.run(['vcgencmd', 'get_throttled'], capture_output=True, text=True).stdout.strip()
    return state


def platform_info(cpus):
    return dict(page_size=os.sysconf('SC_PAGE_SIZE'), device_model=(_read('/proc/device-tree/model') or '').strip('\x00') or None,
                governor={c: _read(f'/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_governor') for c in cpus},
                freq_min_max_khz={c: [_read(f'/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_{k}_freq') for k in ('min', 'max')] for c in cpus},
                libc=os.confstr('CS_GNU_LIBC_VERSION'), transparent_hugepage=_read('/sys/kernel/mm/transparent_hugepage/enabled'),
                malloc_env={k: os.environ.get(k) for k in MALLOC_VARS})


def load_v8n(cfg, w):
    import numpy as np
    import torch
    from PIL import Image
    from ultralytics import YOLO
    from sponge_sim import provenance as pv
    from sponge_sim.cohorts import REPO
    pert = {}
    if not cfg['clean_only']:
        index = json.loads(Path(cfg['attacks_index']).read_text(encoding='utf-8'))
        if sha256(REPO / 'yolov8n.pt') != index['weights_sha256']:
            raise SystemExit('trọng số yolov8n.pt khác lúc tạo nhiễu loạn')
    for m in ([] if cfg['clean_only'] else cfg['methods']):
        for s in cfg['seeds']:
            item, path = index['items'][f'{m}|{s}'], Path(cfg['attacks_dir']) / f'{m}_seed{s}.npy'
            if sha256(path) != item['sha256']:
                raise SystemExit(f'SHA256 nhiễu loạn lệch attacks_index.json: {m} seed {s}')
            pert[(m, s)] = torch.from_numpy(np.load(path))
    img = {}
    if cfg['img_attacks_dir']:
        idx = json.loads(Path(cfg['img_attacks_index']).read_text(encoding='utf-8'))
        if sha256(REPO / 'yolov8n.pt') != idx['weights_sha256']:
            raise SystemExit('trọng số yolov8n.pt khác lúc tạo nhiễu loạn từng ảnh')
        for i in image_ids(cfg['n_images'], cfg['image_offset']):
            item = idx['items'].get(str(i)) or {}
            path = Path(cfg['img_attacks_dir']) / f'overload_img_{i}.npy'
            if not item or sha256(path) != item['sha256']:
                raise SystemExit(f'SHA256 nhiễu loạn từng ảnh lệch attacks_index_img.json: ảnh {i}')
            img[i] = torch.from_numpy(np.load(path))
    model = YOLO(str(REPO / 'yolov8n.pt')).model.eval().float()
    model.requires_grad_(False)

    def to_tensor(frame):                              # đúng phép co ảnh của provenance.load_image, bỏ bước đọc và giải mã JPEG
        im = frame.resize((320, 320), Image.Resampling.BILINEAR)
        return (torch.from_numpy(np.array(im).copy()).permute(2, 0, 1).float().unsqueeze(0) / 255).contiguous()

    def open_frame(path):
        im = Image.open(path).convert('RGB')
        im.load()
        return im, to_tensor(im)

    def predict(image):
        r = model(image)
        return r[0] if isinstance(r, (tuple, list)) else r
    w.write(dict(kind='perturbations', items={f'{m}|{s}': index['items'][f'{m}|{s}']['sha256'] for m, s in pert},
                 per_image={str(i): idx['items'][str(i)]['sha256'] for i in img}))
    return dict(pert=pert, img=img, open=open_frame, pre=to_tensor, predict=predict, decode=lambda r: pv.decode(r[0]))


def load_v5s(cfg, w):
    import numpy as np
    import torch
    from sponge_sim import yolov5_ref
    from sponge_sim.cohorts import REPO
    model, LoadImages = yolov5_ref.load()             # kiểm SHA-256 trọng số, dừng nếu lệch
    pert, ref = {}, REPO / 'outputs/extended_q1_20261002/reference'
    for m in cfg['methods']:
        for s in cfg['seeds']:
            rec = json.loads((ref / f'{m}_seed{s}.json').read_text(encoding='utf-8'))
            path = REPO / rec['perturbation_file'].replace('\\', '/')
            if yolov5_ref.sha256(path) != rec['trained_float_perturbation_sha256']:
                raise SystemExit(f'SHA256 nhiễu loạn lệch bản ghi: {m} seed {s}')
            pert[(m, s)] = torch.from_numpy(np.load(path))
    w.write(dict(kind='perturbations', items={f'{m}|{s}': hashlib.sha256(p.numpy().tobytes()).hexdigest() for (m, s), p in pert.items()}))

    def open_frame(path):
        _, im, _, _, _ = next(iter(LoadImages(str(path), img_size=640, stride=32, auto=False)))
        return None, torch.from_numpy(im).float()[None] / 255
    return dict(pert=pert, open=open_frame, pre=None, predict=lambda image: model(image)[0], decode=lambda r: yolov5_ref.decode(r[0]))


def arms_of(cfg):
    arms = [('clean_a', 'clean', None, None), ('clean_b', 'clean', None, None)]
    if cfg['clean_only']:
        return arms
    if cfg['alloc_arms']:
        arms += [('reuse_a', 'clean_reuse', None, None), ('reuse_b', 'clean_reuse', None, None)]
    arms += [(m, 'attack', m, s) for m in cfg['methods'] for s in cfg['seeds']]
    if cfg['img_attacks_dir']:
        arms.append(('overload_img', 'attack', 'overload_img', None))
    if cfg['model'] == 'v8n320' and not cfg['alloc_arms']:
        arms.append(('inject_max', 'inject', None, None))
    return arms


def worker(run_dir, cfg):
    from sponge_sim import hw
    cpus = hw.profiles(hw.cpu_topology())[cfg['profile']]
    readback = hw.pin(cpus)
    import torch
    torch.set_num_interop_threads(1)
    verify = hw.verify_pin(cpus, min_effective=cfg['min_effective'])
    torch.set_num_threads(len(cpus))
    from sponge_sim import inject, provenance as pv, timing
    from sponge_sim.backends import BACKENDS
    from sponge_sim.cohorts import REPO
    w = timing.JsonlWriter(run_dir / 'raw.jsonl')
    w.write(dict(kind='pin', profile=cfg['profile'], allowed=cpus, readback=readback, verify=verify, torch_threads=torch.get_num_threads(),
                 platform=platform_info(cpus), state=machine_state(cpus)))
    if not verify['passed']:
        w.close()
        raise SystemExit('verify ghim FAIL -> dừng')
    M = (load_v8n if cfg['model'] == 'v8n320' else load_v5s)(cfg, w)
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    ids, arms = image_ids(cfg['n_images'], cfg['image_offset']), arms_of(cfg)
    injected = None
    if any(a[1] == 'inject' for a in arms):
        seed = cfg['inject_seed_base'] + zlib.crc32(b'2100|2100|80|disjoint') % 100000      # cùng cách đặt seed với E9
        injected, meta = inject.make(2100, 'disjoint', seed, anchors=2100, tau=cfg['tau'], nc=cfg['nc'])
        w.write(dict(kind='inject', n=2100, geometry='disjoint', seed=seed, sha256=meta['sha256']))
    conds = [f'{b}|{c}' for b in cfg['backends'] for c in cfg['caps']]
    orders = timing.latin_blocks(conds, len(ids) * len(arms), cfg['latin_seed'])
    rng, k, ref0 = random.Random(cfg['order_seed']), 0, timing.reference_ms()
    for ii, image_id in enumerate(ids):
        block = ii // cfg['images_per_block']
        if ii % cfg['images_per_block'] == 0:
            w.write(dict(kind='reference', block=block, **timing.drift(timing.reference_ms(), ref0), state=machine_state(cpus), wall_utc=time.time()))
        frame, clean = M['open'](data / 'images' / names[image_id])
        zero = torch.zeros_like(clean[0])
        units = arms[:]
        rng.shuffle(units)
        for name, kind, m, s in units:
            # clean_reuse: cách cũ (E10), dùng lại tensor sạch; các nhánh khác đều cấp phát một bản sao bằng cùng phép tính
            delta = zero if kind != 'attack' else M['img'][image_id] if m == 'overload_img' else M['pert'][(m, s)]
            image = clean if kind == 'clean_reuse' else (clean + delta[None]).clamp(0, 1)
            override = injected if kind == 'inject' else None
            with torch.no_grad():
                decoded = M['decode'](M['predict'](image)) if override is None else override
            n_by_tau = {str(t): int((decoded[:, 4] > t).sum()) for t in (.01, .25)}
            n_classes = int(decoded[decoded[:, 4] > cfg['tau'], 5].unique().numel())
            base = dict(image_id=image_id, arm=name, arm_kind=kind, method=m, seed=s, block=block, n_by_tau=n_by_tau, n_classes=n_classes)
            for rep in range(-cfg['warmup'], cfg['repeats']):
                for pos, cond in enumerate(orders[k]):
                    be, cap = cond.split('|')
                    b, cap = BACKENDS[be], None if cap == 'None' else int(cap)
                    marks, info = [], {}

                    def full():
                        if M['pre'] is not None:
                            info['pre'] = M['pre'](frame)                 # co ảnh thật, chi phí nằm trong đồng hồ
                        marks.append(time.perf_counter_ns())
                        with torch.no_grad():
                            r = M['predict'](image)
                        marks.append(time.perf_counter_ns())
                        d = M['decode'](r)
                        marks.append(time.perf_counter_ns())
                        act, _ = pv.tau_filter(d if override is None else override, cfg['tau'], cap)
                        marks.append(time.perf_counter_ns())
                        out = b.run(b.prepare(act[:, :4], act[:, 4], act[:, 5], cfg['nc']), cfg['iou'])
                        marks.append(time.perf_counter_ns())
                        info['nms_input'] = len(act)
                        return out
                    f0 = faults()
                    t = timing.timed(full)[0]
                    f1 = faults()
                    if rep < 0:
                        continue
                    e = [t['t_start_ns']] + marks
                    w.write(dict(kind='frame', **base, rep=rep, pos=pos, backend=be, cap=cap, total_ns=t['ns'], pre_ns=e[1] - e[0], fwd_ns=e[2] - e[1],
                                 dec_ns=e[3] - e[2], flt_ns=e[4] - e[3], nms_ns=e[5] - e[4], nms_input=info['nms_input'], kept=len(t['result']),
                                 minflt=f1[0] - f0[0], majflt=f1[1] - f0[1], wall_utc=t['wall_utc']))
            k += 1
    w.write(dict(kind='reference', block='end', **timing.drift(timing.reference_ms(), ref0), state=machine_state(cpus), wall_utc=time.time()))
    w.write(dict(kind='pin_end', verify=hw.verify_pin(cpus, min_effective=cfg['min_effective'])))
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--model', required=True, choices=['v8n320', 'v5s640'])
    ap.add_argument('--attacks-dir', help='thư mục .npy của gen_attacks.py (bắt buộc với v8n320)')
    ap.add_argument('--tau', type=float, default=CONFIG['tau'])
    ap.add_argument('--repeats', type=int, default=CONFIG['repeats'])
    ap.add_argument('--n-images', type=int, default=CONFIG['n_images'])
    ap.add_argument('--backends', nargs='+', default=CONFIG['backends'], choices=CONFIG['backends'])
    ap.add_argument('--no-cap-only', action='store_true')
    ap.add_argument('--alloc-arms', action='store_true')
    ap.add_argument('--clean-only', action='store_true')
    ap.add_argument('--image-offset', type=int, default=0)
    ap.add_argument('--attacks-index', default=str(HERE / 'attacks_index.json'))
    ap.add_argument('--img-attacks-dir', help='thư mục overload_img_*.npy (chỉ v8n320)')
    ap.add_argument('--img-attacks-index', default=str(HERE / 'attacks_index_img.json'))
    ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--worker', action='store_true')
    a = ap.parse_args()
    if a.model == 'v8n320' and not a.attacks_dir and not a.clean_only:
        ap.error('v8n320 cần --attacks-dir')
    if a.img_attacks_dir and (a.model != 'v8n320' or a.clean_only):
        ap.error('--img-attacks-dir chỉ dùng cho v8n320, không kèm --clean-only')
    if a.clean_only and (a.model != 'v8n320' or a.alloc_arms):
        ap.error('--clean-only chỉ dùng cho v8n320, không kèm --alloc-arms')
    cfg = {**CONFIG, 'model': a.model, 'attacks_dir': a.attacks_dir, 'tau': a.tau, 'repeats': a.repeats, 'n_images': a.n_images, 'backends': a.backends,
           'caps': [None] if a.no_cap_only else CONFIG['caps'], 'alloc_arms': a.alloc_arms, 'clean_only': a.clean_only, 'image_offset': a.image_offset, 'attacks_index': a.attacks_index,
           'img_attacks_dir': a.img_attacks_dir, 'img_attacks_index': a.img_attacks_index, 'smoke': a.smoke, **(SMOKE if a.smoke else {})}
    run_dir = Path(a.run_dir)
    if a.worker:
        worker(run_dir, cfg)
        return
    run_dir.mkdir(parents=True, exist_ok=False)
    from sponge_sim import manifest
    manifest.write(run_dir / 'manifest.json', manifest.build(cfg))
    t0 = time.time()
    subprocess.run([sys.executable, '-X', 'utf8', '-B', __file__, *sys.argv[1:], '--worker'], check=True)
    print(f'[RT] xong sau {time.time() - t0:.1f}s\n[RT] DONE', flush=True)


if __name__ == '__main__':
    main()
