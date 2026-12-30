"""Nhiễu loạn Overload riêng từng ảnh cho mô hình thứ hai: YOLOv5s, 320 px. Dùng NGUYÊN `optimise` và CONFIG của rt_deadline/gen_attacks.py (160 bước, L2 <= 35).
YOLOv5s có objectness, nên ở đây điểm lớp = objectness * điểm lớp, đúng cách tính của Overload gốc và của yolov5_ref.decode.
    python -X utf8 studies/ext_20261230/gen_img_v5s.py --images studies/rt_confirm/images_confirm.json --out <thư mục mới> [--n-images 200]"""
import argparse, importlib.util, json, sys, time
from pathlib import Path
SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('gen', SIM / 'studies/rt_deadline/gen_attacks.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def as_v8(raw):                                        # [1, A, 85] (xywh, obj, lớp) -> [1, 4 + 80, A] như gen_attacks.forward chờ
    import torch
    r = raw.transpose(1, 2)
    return torch.cat([r[:, :4], r[:, 4:5] * r[:, 5:]], 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--images', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--skip', type=int, default=0, help='chia phần để chạy song song; mỗi ảnh tối ưu độc lập nên cách chia không đổi thuật toán')
    ap.add_argument('--n-images', type=int, default=200)
    ap.add_argument('--steps', type=int, default=g.CONFIG['per_image_steps'])
    a = ap.parse_args()
    import numpy as np
    import torch
    from sponge_sim import yolov5_ref as y5
    from sponge_sim.attacks_provenance import load_image_canvas
    from sponge_sim.cohorts import REPO
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    cfg = {**g.CONFIG, 'model': 'yolov5s (tham chiếu Underload)', 'per_image_steps': a.steps}
    torch.set_num_threads(cfg['torch_threads'])
    net, _ = y5.load()
    model = lambda x: as_v8(net(x)[0])
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    count = lambda x: {str(t): int((g.scores_of(g.forward(model, x)) > t).sum()) for t in (.01, .25)}
    items = {}
    for i in json.loads(Path(a.images).read_text(encoding='utf-8'))['ids'][a.skip:a.skip + a.n_images]:
        t0, src = time.time(), data / 'images' / names[i]
        x = load_image_canvas(src, cfg['canvas'])
        p, steps, _ = g.optimise(model, [x] * a.steps, 'overload', cfg, skip_empty=False)
        path = out / f'overload_img_{i}.npy'
        np.save(path, p.numpy().astype('float32'))
        with torch.no_grad():
            n, m = count(x), count((x + p[None]).clamp(0, 1))
        items[str(i)] = dict(file=path.name, sha256=g.sha256(path), image_sha256=g.sha256(src), steps=steps, l2=float(p.norm()), n_clean=n, n_attacked=m, seconds=time.time() - t0)
        print(i, items[str(i)], flush=True)
    index = dict(config=cfg, per_image=True, script_sha256=g.sha256(__file__), optimiser_sha256=g.sha256(g.__file__), weights_sha256=y5.WEIGHT_SHA256, items=items,
                 versions=dict(python=sys.version, torch=torch.__version__))
    (out / 'attacks_index.json').write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
