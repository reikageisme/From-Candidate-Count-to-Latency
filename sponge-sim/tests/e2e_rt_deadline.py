"""Kiểm TRỌN CHUỖI trên máy Linux có torch, KHÔNG cần COCO, trọng số thật hay khóa xung (chỉ kiểm mã, số đo vô nghĩa):
tạo nhiễu loạn -> hiệu chuẩn khung sạch -> chốt thời hạn -> đo tấn công -> nhánh allocator -> phân tích; rồi kiểm nhất quán của bản ghi.

    python -X utf8 tests/e2e_rt_deadline.py
Mô hình YOLOv8n khởi tạo ngẫu nhiên, ảnh nhiễu. Không đặt tên test_* vì pytest trên máy không có torch sẽ hỏng.
"""
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
RT = SIM / 'studies/rt_deadline'


def build_repo(repo, classes=(8,)):
    """classes: các lớp mô hình giả được phép dự đoán. Một lớp, hộp to: cỡ chục vật thể mỗi ảnh như ảnh thật (coco128: nhiều nhất 17); None (80 lớp): cảnh cực đông."""
    import numpy as np
    import torch
    from PIL import Image
    from ultralytics import YOLO
    sys.path.insert(0, str(SIM / 'src'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('e5run', SIM / 'studies/e5_protocol/run.py')
    e5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(e5)
    from sponge_sim.attacks_provenance import load_image_canvas
    rng, torch_seed = np.random.default_rng(0), torch.manual_seed(0)
    train, val = repo / 'outputs/datasets/coco128/images/train2017', repo / 'outputs/datasets/coco_val2017_extended'
    train.mkdir(parents=True)
    (val / 'images').mkdir(parents=True)
    img = lambda: Image.fromarray(rng.integers(0, 256, (120, 160, 3), dtype=np.uint8))
    for i in range(128):
        img().save(train / f'{i:012d}.jpg')
    names = {i: f'{i:012d}.jpg' for i in e5.IMAGE_IDS}
    for n in names.values():
        img().save(val / 'images' / n)
    (val / 'instances_subset.json').write_text(json.dumps(dict(images=[dict(id=i, file_name=n) for i, n in names.items()])), encoding='utf-8')
    y = YOLO('yolov8n.yaml')
    # Đưa điểm lớp về quanh 0,25 để vừa có ứng viên vừa có nền. Sửa 29/12/2026 sau lần chạy thật đầu tiên: mạng khởi tạo ngẫu nhiên có BatchNorm
    # chưa có thống kê nên tín hiệu tắt về 0, mọi điểm bằng đúng sigmoid(bias) và không ứng viên nào vượt 0,25. Vì vậy: cho BatchNorm học thống kê
    # trên ảnh nhiễu, rồi dịch bias để 30% ứng viên vượt 0,25 (trên 300, đủ để kiểm cả nhánh top-300).
    x = torch.cat([load_image_canvas(train / f'{i:012d}.jpg', 320) for i in range(8)])
    heads = [h[-1] for h in y.model.model[-1].cv3]
    with torch.no_grad():
        for m in y.model.modules():
            if isinstance(m, torch.nn.BatchNorm2d):
                m.reset_running_stats()
                m.momentum = None                      # trung bình cộng dồn thay cho trung bình trượt
        y.model.train()
        y.model(x)
        y.model.eval()
        off = torch.zeros(80) if classes is None else torch.full((80,), -12.).index_fill_(0, torch.tensor(classes), 0.)
        for h in heads:
            h.bias.copy_(off)
        for h in y.model.model[-1].cv2:
            h[-1].bias.view(4, 16)[:, -1] += 8.        # hộp to nên NMS gộp gần hết
        s = y.model(x)[0][:, 4:].amax(1)
        shift = torch.logit(torch.tensor(.25)) - torch.logit(torch.quantile(s.flatten(), .7))
        for h in heads:
            h.bias.copy_(off + shift)
        n = (y.model(x)[0][:, 4:].amax(1) > .25).sum(1)
    assert (n > 300).all() and (n < 2100).all(), f'mô hình giả không có đủ cả ứng viên lẫn nền: {n.tolist()}'
    y.save(str(repo / 'yolov8n.pt'))


def run(*cmd, env=None):
    r = subprocess.run([sys.executable, '-X', 'utf8', *map(str, cmd)], env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'HỎNG: {cmd}\n{r.stdout[-3000:]}\n{r.stderr[-6000:]}')
    return r.stdout


def frames(d):
    rows = [json.loads(x) for x in (d / 'raw.jsonl').open(encoding='utf-8')]
    return [r for r in rows if r['kind'] == 'frame'], rows


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        repo = t / 'repo'
        repo.mkdir()
        build_repo(repo)
        cpus = sorted(os.sched_getaffinity(0))[:2]
        env = {**os.environ, 'SPONGE_REPO_ROOT': str(repo), 'SPONGE_PROFILES': json.dumps({'P1_cpu2': cpus}), 'YOLO_CONFIG_DIR': str(t)}
        run(RT / 'gen_attacks.py', '--out', t / 'att', '--seeds', *range(5), '--smoke', env=env)
        run(RT / 'gen_attacks.py', '--out', t / 'att2', '--smoke', env=env)
        index = json.loads((t / 'att/attacks_index.json').read_text(encoding='utf-8'))
        again = json.loads((t / 'att2/attacks_index.json').read_text(encoding='utf-8'))
        assert {k: v['sha256'] for k, v in index['items'].items()} == {k: v['sha256'] for k, v in again['items'].items()}, 'tạo nhiễu loạn không tất định'
        for k, v in index['items'].items():
            assert v['steps'] > 0 and 0 < v['l2'] <= 35.01 and v['min'] >= 0 and v['max'] <= 1, (k, v)
        # cảnh cực đông (hàng trăm vật thể, trọng số lưới âm): cận L2 và khoảng [0, 1] vẫn phải giữ
        crowd = t / 'crowd'
        crowd.mkdir()
        build_repo(crowd, classes=None)
        run(RT / 'gen_attacks.py', '--out', t / 'att3', '--smoke', env={**env, 'SPONGE_REPO_ROOT': str(crowd)})
        for k, v in json.loads((t / 'att3/attacks_index.json').read_text(encoding='utf-8'))['items'].items():
            assert v['l2'] <= 35.01 and v['min'] >= 0 and v['max'] <= 1, (k, v)
        # smoke chỉ tạo seed 0; nhân bản cho 5 seed để runner đủ nhánh
        for m in ('overload', 'phantom_sponges'):
            for s in range(1, 5):
                (t / f'att/{m}_seed{s}.npy').write_bytes((t / f'att/{m}_seed0.npy').read_bytes())
                index['items'][f'{m}|{s}'] = index['items'][f'{m}|0']
        (t / 'att/attacks_index.json').write_text(json.dumps(index), encoding='utf-8')
        v8 = [RT / 'run.py', '--model', 'v8n320', '--smoke', '--attacks-dir', t / 'att', '--attacks-index', t / 'att/attacks_index.json']

        run(RT / 'run.py', '--model', 'v8n320', '--smoke', '--clean-only', '--image-offset', 50, '--no-cap-only', '--run-dir', t / 'calib', env=env)
        calib, _ = frames(t / 'calib')
        assert {r['arm_kind'] for r in calib} == {'clean'}
        print(run('-c', f"import sys; sys.path.insert(0, {str(RT)!r}); import choose_deadline as c; print('thời hạn thử:', c.choose({str(t / 'calib')!r})['fps'])").strip())

        run(RT / 'gen_attacks.py', '--per-image', '--out', t / 'attimg', '--smoke', env=env)
        iimg = json.loads((t / 'attimg/attacks_index_img.json').read_text(encoding='utf-8'))['items']
        assert len(iimg) == 2
        for k, v in iimg.items():
            assert v['steps'] == 4 and 0 < v['l2'] <= 35.01 and v['min'] >= 0 and v['max'] <= 1, (k, v)
        per_img = ['--img-attacks-dir', t / 'attimg', '--img-attacks-index', t / 'attimg/attacks_index_img.json']
        run(*v8, *per_img, '--run-dir', t / 'rt', env=env)
        fr, rows = frames(t / 'rt')
        assert len(fr) == 2 * 14 * 2 * 8, len(fr)                                  # ảnh x nhánh x lặp x (backend x cap)
        assert not {r['image_id'] for r in fr} & {r['image_id'] for r in calib}, 'ảnh hiệu chuẩn trùng ảnh đo'
        assert set(Counter((r['image_id'], r['arm'], r['seed'], r['backend'], r['cap']) for r in fr).values()) == {2}
        for r in fr:
            parts = sum(r[k] for k in ('pre_ns', 'fwd_ns', 'dec_ns', 'flt_ns', 'nms_ns'))
            assert 0 <= r['total_ns'] - parts < 2e6 and min(r[k] for k in ('pre_ns', 'fwd_ns', 'nms_ns')) > 0, r
            n = r['n_by_tau']['0.25']
            assert r['nms_input'] == (n if r['cap'] is None else min(n, 300)) and r['kept'] <= 300, r
            assert r['arm'] != 'inject_max' or n == 2100
            # mỗi ảnh phải nhận đúng nhiễu loạn của chính nó: số ứng viên trong lúc đo = số đã ghi lúc tạo
            assert r['arm'] != 'overload_img' or r['n_by_tau'] == iimg[str(r['image_id'])]['n_attacked'], r
        pin = next(r for r in rows if r['kind'] == 'pin')
        assert pin['platform']['page_size'] in (4096, 16384, 65536) and pin['torch_threads'] == len(cpus)
        manifest = json.loads((t / 'rt/manifest.json').read_text(encoding='utf-8'))
        assert manifest['config']['tau'] == .25 and manifest['weights']['sha256'] == index['weights_sha256']

        run(*v8, '--no-cap-only', '--alloc-arms', '--backends', 'tv_nms', 'ultra_native', '--run-dir', t / 'alloc', env=env)
        al, _ = frames(t / 'alloc')
        assert {r['arm_kind'] for r in al} == {'clean', 'clean_reuse', 'attack'}
        same = {(r['image_id'], r['n_by_tau']['0.25']) for r in al if r['arm_kind'] != 'attack'}
        assert len(same) == 2, 'nhánh sạch bản sao và dùng lại tensor phải cho cùng ứng viên'

        for d in ('rt', 'alloc'):
            run(RT / 'analyze.py', t / d, t / f'{d}.json', '--deadline-ms', 100)
            cells = json.loads((t / f'{d}.json').read_text(encoding='utf-8'))['cells']
            assert cells and all(c['arms'] for c in cells.values())
        bad = t / 'att/overload_seed3.npy'
        bad.write_bytes(bad.read_bytes()[:-4] + b'\0\0\0\1')
        r = subprocess.run([sys.executable, *map(str, v8), '--run-dir', str(t / 'tampered')], env=env, capture_output=True, text=True)
        assert r.returncode and 'SHA256' in r.stderr, 'phải từ chối nhiễu loạn bị đổi'
        a, b = sorted((t / 'attimg').glob('*.npy'))
        x, y = a.read_bytes(), b.read_bytes()
        a.write_bytes(y)                               # tráo nhiễu loạn của hai ảnh
        b.write_bytes(x)
        bad.write_bytes((t / 'att/overload_seed0.npy').read_bytes())
        r = subprocess.run([sys.executable, *map(str, v8 + per_img), '--run-dir', str(t / 'swapped')], env=env, capture_output=True, text=True)
        assert r.returncode and 'từng ảnh lệch' in r.stderr, 'phải từ chối khi nhiễu loạn hai ảnh bị tráo'
    print('E2E OK')


if __name__ == '__main__':
    main()
