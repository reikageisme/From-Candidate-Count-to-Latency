"""Kiểm kỹ thuật một phiên, KHÔNG in độ trễ nào: đủ khung, số ứng viên lúc đo = số ghi lúc tạo nhiễu loạn, ghim, tham chiếu, page fault, khung nào cũng có mốc thời gian hợp lệ.
    python -X utf8 studies/rt_confirm/check_run.py <thư mục phiên>"""
import json, sys
from collections import Counter
from pathlib import Path
root, index = Path(sys.argv[1]), json.loads(Path(__file__).with_name('attacks_index_confirm.json').read_text(encoding='utf-8'))['items']
bad = 0
for p in sorted(root.glob('cores*/*/run/raw.jsonl')):
    rows = [json.loads(x) for x in p.open(encoding='utf-8')]
    fr = [r for r in rows if r['kind'] == 'frame']
    cnt = Counter((r['image_id'], r['arm'], r['backend'], r['cap']) for r in fr)
    n_ok = all(r['n_by_tau'] == index[str(r['image_id'])]['n_attacked'] for r in fr if r['arm'] == 'overload_img') and all(r['n_by_tau'] == index[str(r['image_id'])]['n_clean'] for r in fr if r['arm_kind'] == 'clean')
    cap_ok = all(r['nms_input'] == (r['n_by_tau']['0.25'] if r['cap'] is None else min(300, r['n_by_tau']['0.25'])) for r in fr)
    t_ok = all(min(r[k] for k in ('pre_ns', 'fwd_ns', 'dec_ns', 'flt_ns', 'nms_ns')) > 0 and 0 <= r['total_ns'] - sum(r[k] for k in ('pre_ns', 'fwd_ns', 'dec_ns', 'flt_ns', 'nms_ns')) for r in fr)
    ref, pins = [r for r in rows if r['kind'] == 'reference'], [r['verify']['passed'] for r in rows if r['kind'] in ('pin', 'pin_end')]
    ok = n_ok and cap_ok and t_ok and len(cnt) == len({r['image_id'] for r in fr}) * 32 and len(set(cnt.values())) == 1 and pins == [True, True]
    bad += not ok
    print(p.relative_to(root), 'khung', len(fr), 'ảnh', len({r['image_id'] for r in fr}), 'lần/ô', set(cnt.values()), 'ứng viên', n_ok, cap_ok, 'mốc', t_ok, 'ghim', pins, 'tham chiếu cờ', sum(r['flagged'] for r in ref), '/', len(ref), 'khung có page fault', sum(r['minflt'] > 0 for r in fr), 'OK' if ok else 'HỎNG')
for p in sorted((root / 'alloc').glob('p*.jsonl')):
    rows = [json.loads(x) for x in p.open(encoding='utf-8')]
    env = rows[0]['platform']['malloc_env']
    fixed = all(env.values())
    ok = rows[-1]['kind'] == 'done' and fixed == (p.stem[-1] == 'F') and len(set(Counter((r['image_id'], r['arm'], r['seed']) for r in rows if r['kind'] == 'frame').values())) == 1
    bad += not ok
    print(p.name, 'khung', sum(r['kind'] == 'frame' for r in rows), 'glibc cố định', fixed, 'OK' if ok else 'HỎNG')
print('TẤT CẢ OK' if not bad else f'{bad} HỎNG')
sys.exit(bool(bad))
