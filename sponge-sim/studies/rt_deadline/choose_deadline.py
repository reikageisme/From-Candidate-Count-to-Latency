"""Chốt thời hạn CHỈ từ khung sạch, theo luật đã đăng ký, trước khi đo bất kỳ khung bị tấn công nào.

    python -X utf8 studies/rt_deadline/choose_deadline.py <run-dir của phiên --clean-only> <deadline.json>

Luật: trong các tốc độ khung thông dụng 30, 15, 10, 5 FPS, lấy tốc độ CAO NHẤT mà ở MỌI backend (không cap) khung sạch có p99 <= thời hạn và tỷ lệ
trễ hạn <= 1%. Không mức nào đạt thì dừng: cấu hình này không có thời hạn hợp lệ. Từ chối chạy nếu dữ liệu có nhánh khác nhánh sạch.
Lưu ý khi viết bài: chọn mức cao nhất còn kịp nghĩa là phần dư thời gian có thể nhỏ, có lợi cho tấn công; vì vậy phải báo thêm mọi mức FPS.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

LADDER = (30, 15, 10, 5)


def choose(run_dir):
    raw = Path(run_dir) / 'raw.jsonl'
    rows = [json.loads(line) for line in raw.open(encoding='utf-8')]
    frames = [r for r in rows if r['kind'] == 'frame']
    if not frames or not any(r['kind'] == 'pin_end' for r in rows):
        raise SystemExit('phiên hiệu chuẩn chưa chạy hết')
    if {r['arm_kind'] for r in frames} != {'clean'}:
        raise SystemExit('dữ liệu hiệu chuẩn có nhánh không phải sạch: không được dùng để chốt thời hạn')
    ms = {b: np.array([r['total_ns'] / 1e6 for r in frames if r['backend'] == b and r['cap'] is None]) for b in sorted({r['backend'] for r in frames})}
    p99 = {b: float(np.quantile(x, .99)) for b, x in ms.items()}
    table = {str(f): {b: float((x > 1000 / f).mean()) for b, x in ms.items()} for f in LADDER}
    fps = next((f for f in LADDER if all(p99[b] <= 1000 / f and table[str(f)][b] <= .01 for b in ms)), None)
    return dict(rule='highest of 30/15/10/5 FPS with clean p99 <= deadline and miss ratio <= 1% for every back-end', fps=fps, deadline_ms=fps and 1000 / fps,
                clean_p50_ms={b: float(np.median(x)) for b, x in ms.items()}, clean_p99_ms=p99, clean_miss_by_fps=table, frames_per_backend={b: len(x) for b, x in ms.items()},
                images=sorted({r['image_id'] for r in frames}), raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(), chosen_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))


if __name__ == '__main__':
    out = Path(sys.argv[2])
    if out.exists():
        raise SystemExit(f'{out} đã có: thời hạn chỉ được chốt một lần')
    res = choose(sys.argv[1])
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(res['fps'], 'FPS', res['clean_p99_ms'])
    if res['fps'] is None:
        raise SystemExit('KHÔNG có thời hạn nào đạt khi sạch')
