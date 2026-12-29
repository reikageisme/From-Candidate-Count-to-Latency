"""Tạo nhiễu loạn toàn ảnh (biến thể Overload và Phantom Sponges) cho YOLOv8n, 320 px. Viết 29/12/2026.

Vì sao cần: nhiễu loạn E10 tối ưu cho YOLOv5s 640 px, không dùng được cho cấu hình kịp hạn 33,3 ms (YOLOv8n 320 px).

SOURCE (viết lại công thức, không sửa bản gốc): outputs/vendor_underload/latency_attack.py (phantom_sponges, overload) và adv_loss.py
(max_objects, bboxes_area, overload_loss) của kho Underload, commit 33fb5f348790535a2c819b2cf38a13bebf8a8e54.
Giữ nguyên: bước dấu gradient 1/255, một ảnh mỗi bước, chiếu L2 rồi clamp [0, 1], Overload 1 epoch với trọng số lưới 5x5,
Phantom 3 epoch với l1 = 1, l2 = 10, l3 = 0, lớp đích 8, ngưỡng 0,25; tập huấn luyện coco128 (train2017) xáo bằng Random(20775 + seed).
KHÁC, khai rõ (biến thể thích ứng, không phải tái lập bài gốc):
  1. YOLOv8 không có objectness: điểm ứng viên = max điểm lớp, thay cho objectness * điểm lớp.
  2. Ảnh co thẳng về 320x320 như pipeline YOLOv8n của bài (không letterbox), nên lưới 5x5 phủ cả ảnh.
  3. Cận L2 = 35 thay cho 70: cùng năng lượng trung bình mỗi điểm ảnh (640 -> 320 giảm 4 lần số điểm, nên chuẩn L2 giảm 2 lần).
Không đụng ảnh kiểm tra (val2017): chỉ ghi số ứng viên trên ảnh huấn luyện.

    python -X utf8 studies/rt_deadline/gen_attacks.py --out <thư mục mới> [--seeds 0 1 2 3 4] [--smoke]
    python -X utf8 studies/rt_deadline/gen_attacks.py --per-image --out <thư mục mới>      (PHƯƠNG ÁN, chỉ dùng nếu PREREG chọn)
--per-image: thêm nhánh `overload_img`: cùng thuật toán Overload nhưng tối ưu RIÊNG cho từng ảnh trong 50 ảnh đo (white-box, đúng mô hình đe dọa của Overload gốc:
một nhiễu loạn cho một ảnh). Số bước 160 chọn trên ảnh HUẤN LUYỆN (24 ảnh coco128: trung vị ứng viên 18 -> 1194). Có nhìn ảnh đo, không nhìn độ trễ.
Sau đó chép attacks_index.json vào studies/rt_deadline/ và commit TRƯỚC tag; run.py kiểm SHA-256 từng file (dừng nếu lệch).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))

CONFIG = dict(model='yolov8n.pt', canvas=320, conf=.25, iou=.45, step=1 / 255, l2_bound=35.0, target_class=8, grid=5,
              phantom_epochs=3, phantom_l1=1., phantom_l2=10., overload_epochs=1, order_seed_offset=20775, torch_threads=4,
              per_image_steps=160, n_images=50,
              vendor_commit='33fb5f348790535a2c819b2cf38a13bebf8a8e54')
METHODS = ('overload', 'phantom_sponges')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def forward(model, x):
    raw = model(x)
    raw = raw[0] if isinstance(raw, (tuple, list)) else raw      # [1, 4 + nc, A], hộp xywh theo điểm ảnh, điểm lớp đã sigmoid
    if raw.ndim != 3 or raw.shape[1] <= 6:
        raise ValueError(f'đầu ra YOLOv8 lạ: {tuple(raw.shape)}')
    return raw


def scores_of(raw):
    return raw[0, 4:].max(0).values


def box_area_loss(raw, canvas, conf):
    """Trung bình diện tích hộp (chuẩn hóa) của ứng viên vượt ngưỡng; None nếu không có ứng viên (bản gốc trả NaN và bỏ qua)."""
    keep = scores_of(raw) > conf
    if not bool(keep.any()):
        return None
    wh = raw[0][2:4][:, keep]
    return (wh[0] * wh[1]).mean() / (canvas * canvas)


def overload_objective(raw, cfg):                      # cực đại: tổng tanh(điểm) + diện tích (đúng dấu cộng của mã gốc)
    loss = scores_of(raw).tanh().sum()
    area = box_area_loss(raw, cfg['canvas'], cfg['conf'])
    return loss if area is None else loss + area


def phantom_objective(raw, cfg):                       # cực tiểu
    s = scores_of(raw)
    target = raw[0, 4 + cfg['target_class']]
    margin = (cfg['conf'] - target[s < cfg['conf']]).clamp(min=0).sum() / s.numel()
    loss = cfg['phantom_l1'] * margin
    area = box_area_loss(raw, cfg['canvas'], cfg['conf'])
    return loss if area is None else loss + cfg['phantom_l2'] * area


def project(p, bound):
    n = float(p.norm())
    return (p * min(1., bound / n) if n > 0 else p).clamp(0, 1)


def grid_weights(boxes, canvas, grid):
    """Trọng số chú ý không gian của Overload: ô có nhiều vật thể thì nhiễu giảm. boxes: danh sách (x1, y1, x2, y2) sau NMS của ảnh sạch."""
    c, out = canvas / grid, {}
    for i in range(grid):
        for j in range(grid):
            x1, y1, x2, y2 = i * c, j * c, (i + 1) * c, (j + 1) * c
            hit = sum(1 for b in boxes if max(0., min(x2, b[2]) - max(x1, b[0])) * max(0., min(y2, b[3]) - max(y1, b[1])) > 0)
            out[(i, j)] = 1 - (0.05 * len(boxes) * hit) / (grid * grid)
    return out


def optimise(model, images, method, cfg, skip_empty=True):
    import torch
    from torchvision.ops import batched_nms
    from sponge_sim.provenance import xywh_to_xyxy
    canvas = cfg['canvas']
    pert, steps, skipped = torch.zeros(3, canvas, canvas), 0, 0
    for _ in range(cfg['overload_epochs' if method == 'overload' else 'phantom_epochs']):
        for clean in images:
            weights = None
            if method == 'overload':
                with torch.no_grad():
                    raw = forward(model, clean)[0]
                    conf, cls = raw[4:].max(0)
                    k = conf > cfg['conf']
                    b = xywh_to_xyxy(raw[:4, k].T)
                    boxes = b[batched_nms(b, conf[k], cls[k], cfg['iou'])[:300]].tolist()
                if not boxes and skip_empty:           # như bản gốc: bỏ qua ảnh không có phát hiện (nhánh từng ảnh thì vẫn tấn công, trọng số 1)
                    skipped += 1
                    continue
                weights = grid_weights(boxes, canvas, cfg['grid']) if boxes else None
            cur = pert.clone().requires_grad_(True)
            raw = forward(model, (clean + cur[None]).clamp(0, 1))
            if method == 'overload':
                g, = torch.autograd.grad(overload_objective(raw, cfg), cur)
                nxt = cur.detach() + cfg['step'] * g.sign()
            else:
                g, = torch.autograd.grad(phantom_objective(raw, cfg), cur)
                nxt = cur.detach() - cfg['step'] * g.sign()
            if not torch.isfinite(nxt).all():
                raise RuntimeError('nhiễu loạn không hữu hạn')
            pert = project(nxt, cfg['l2_bound'])
            if weights:
                e = [int(i * canvas / cfg['grid']) for i in range(cfg['grid'] + 1)]
                for (i, j), w in weights.items():
                    pert[:, e[j]:e[j + 1], e[i]:e[i + 1]] *= w
            steps += 1
    # Trọng số lưới nhân SAU phép chiếu (như mã gốc) nên ảnh cuối quá đông vật thể có thể để lại giá trị âm hoặc vượt cận L2. Chiếu lần cuối để giữ đúng
    # cam kết ||p||2 <= l2_bound, p trong [0, 1]. Trên coco128 trọng số nhỏ nhất là 0,76 (29/12/2026) nên bước này không đổi nhiễu loạn thật.
    return project(pert, cfg['l2_bound']), steps, skipped


def per_image(model, cfg, out, repo):
    """Một nhiễu loạn cho mỗi ảnh đo. Tên file và thứ tự ảnh lấy đúng danh sách của run.py."""
    import importlib.util
    import numpy as np
    import torch
    from sponge_sim.attacks_provenance import load_image_canvas
    spec = importlib.util.spec_from_file_location('rtrun', Path(__file__).with_name('run.py'))
    rt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rt)
    data = repo / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    steps, items = (4 if cfg['smoke'] else cfg['per_image_steps']), {}
    count = lambda x: [int((scores_of(forward(model, x)) > t).sum()) for t in (.01, .25)]
    for i in rt.image_ids(rt.SMOKE['n_images'] if cfg['smoke'] else cfg['n_images']):
        t0, src = time.time(), data / 'images' / names[i]
        x = load_image_canvas(src, cfg['canvas'])
        pert, done, _ = optimise(model, [x] * steps, 'overload', cfg, skip_empty=False)
        path = out / f'overload_img_{i}.npy'
        np.save(path, pert.numpy().astype('float32'))
        with torch.no_grad():
            n, m = count(x), count((x + pert[None]).clamp(0, 1))
        items[str(i)] = dict(file=path.name, sha256=sha256(path), image_sha256=sha256(src), steps=done, l2=float(pert.norm()), min=float(pert.min()), max=float(pert.max()),
                             n_clean={'0.01': n[0], '0.25': n[1]}, n_attacked={'0.01': m[0], '0.25': m[1]}, seconds=time.time() - t0)
        print('overload_img', i, items[str(i)], flush=True)
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0, 1, 2, 3, 4])
    ap.add_argument('--smoke', action='store_true', help='4 ảnh, seed 0: chỉ kiểm mã chạy được')
    ap.add_argument('--per-image', action='store_true', help='nhánh overload_img: một nhiễu loạn cho mỗi ảnh đo')
    a = ap.parse_args()
    import numpy as np
    import torch
    import torchvision
    import ultralytics
    from ultralytics import YOLO
    from sponge_sim.attacks_provenance import load_image_canvas
    from sponge_sim.cohorts import REPO
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    cfg = {**CONFIG, 'smoke': a.smoke}
    torch.set_num_threads(cfg['torch_threads'])
    model = YOLO(str(REPO / cfg['model'])).model.eval().float()
    model.requires_grad_(False)
    if a.per_image:
        items = per_image(model, cfg, out, REPO)
        index = dict(config=cfg, per_image=True, script_sha256=sha256(__file__), weights_sha256=sha256(REPO / cfg['model']), items=items,
                     versions=dict(python=sys.version, torch=torch.__version__, torchvision=torchvision.__version__, ultralytics=ultralytics.__version__))
        (out / 'attacks_index_img.json').write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        print('DONE', flush=True)
        return
    files = sorted((REPO / 'outputs/datasets/coco128/images/train2017').glob('*.jpg'))
    if len(files) != 128:
        raise SystemExit(f'coco128 phải có 128 ảnh, thấy {len(files)}')
    items = {}
    for seed in (a.seeds[:1] if a.smoke else a.seeds):
        order = files[:]
        random.Random(cfg['order_seed_offset'] + seed).shuffle(order)
        order = order[:4] if a.smoke else order
        images = [load_image_canvas(p, cfg['canvas']) for p in order]
        for method in METHODS:
            t0 = time.time()
            pert, steps, skipped = optimise(model, images, method, cfg)
            path = out / f'{method}_seed{seed}.npy'
            np.save(path, pert.numpy().astype('float32'))
            with torch.no_grad():
                n = [[int((scores_of(forward(model, x)) > t).sum()) for t in (.01, .25)] for x in images]
                m = [[int((scores_of(forward(model, (x + pert[None]).clamp(0, 1))) > t).sum()) for t in (.01, .25)] for x in images]
            items[f'{method}|{seed}'] = dict(file=path.name, sha256=sha256(path), steps=steps, skipped=skipped, l2=float(pert.norm()),
                                             min=float(pert.min()), max=float(pert.max()), seconds=time.time() - t0,
                                             train_median_n_clean={'0.01': float(np.median([r[0] for r in n])), '0.25': float(np.median([r[1] for r in n]))},
                                             train_median_n_attacked={'0.01': float(np.median([r[0] for r in m])), '0.25': float(np.median([r[1] for r in m]))})
            print(method, seed, items[f'{method}|{seed}'], flush=True)
    index = dict(config=cfg, script_sha256=sha256(__file__), weights_sha256=sha256(REPO / cfg['model']),
                 train_files_sha256={p.name: sha256(p) for p in files}, items=items,
                 versions=dict(python=sys.version, torch=torch.__version__, torchvision=torchvision.__version__, ultralytics=ultralytics.__version__))
    (out / 'attacks_index.json').write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
