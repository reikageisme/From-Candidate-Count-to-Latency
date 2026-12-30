"""Cấp phát bộ nhớ: chạy LẠI đúng mã phiên 28/11 (studies/e10r_reference_rerun/run.py, không sửa) trong nhiều TIẾN TRÌNH độc lập, đổi chéo glibc mặc định / cố định.
Mỗi lần gọi = một tiến trình. Khác bản gốc đúng hai chỗ, đều qua cấu hình: hạt giống thứ tự nhánh (--order-seed) và danh sách ảnh (--first, --n-images).
--order-seed 10202 --first 0 cho đúng chuỗi đơn vị của ba ảnh đầu ngày 28/11 (để xem mức page fault có tất định theo thứ tự cấp phát hay không).
Biến glibc do script phiên đặt trước khi gọi; ở đây chỉ được ghi lại (kind='pin')."""
import argparse, importlib.util, json, subprocess, sys
from pathlib import Path
SIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM / 'src'))
spec = importlib.util.spec_from_file_location('e10r', SIM / 'studies/e10r_reference_rerun/run.py')
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--order-seed', type=int, required=True)
    ap.add_argument('--first', type=int, default=0)
    ap.add_argument('--n-images', type=int, default=3)
    ap.add_argument('--repeats', type=int, default=20)
    ap.add_argument('--worker', action='store_true')
    a = ap.parse_args()
    d = Path(a.run_dir)
    cfg = {**e.CONFIG, 'n_images': a.n_images, 'order_seed': a.order_seed, 'micro_repeats': a.repeats, 'pipeline_repeats': a.repeats, 'first': a.first, 'smoke': False, 'experiment': 'ALLOC_E10R'}
    goc = e.image_ids
    e.image_ids = lambda n: goc(a.first + n)[a.first:]
    if a.worker:                                           # tiến trình riêng, ghim trước khi torch tạo luồng, như bản gốc
        e.worker(d, cfg)
        sys.exit(0)
    d.mkdir(parents=True, exist_ok=False)
    from sponge_sim import manifest
    manifest.write(d / 'manifest.json', manifest.build(cfg, extra_files=[SIM / 'studies/e10r_reference_rerun/run.py']))
    subprocess.run([sys.executable, '-X', 'utf8', '-B', __file__, *sys.argv[1:], '--worker'], check=True)
    print('DONE', flush=True)
