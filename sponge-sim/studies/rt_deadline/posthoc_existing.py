"""POST HOC (29/12/2026): p50/p95/p99 và tỷ lệ khung vượt thời hạn từ bản ghi thô ĐÃ CÓ của phiên nhiều lõi 04/12/2026. Không đo mới, chỉ đọc.

Thời hạn được xét SAU khi đã thấy dữ liệu, nên báo đủ mọi mức FPS. Thời gian ở đây bắt đầu từ tensor đã dựng (KHÔNG gồm co ảnh, khoảng 5 ms ở 320 px).
    python -X utf8 studies/rt_deadline/posthoc_existing.py <out.json>
"""
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2] / 'results/amd_multicore_20261204/full-01'
FPS = (60, 30, 25, 20, 15, 10, 5)


def summary(ms):
    x = np.asarray(ms)
    return dict(n=len(x), p50=float(np.quantile(x, .5)), p95=float(np.quantile(x, .95)), p99=float(np.quantile(x, .99)), max=float(x.max()),
                miss_by_fps={str(f): float((x > 1000 / f).mean()) for f in FPS})


out = dict(note=__doc__, sources={}, injection_yolov8n_320={}, attacks_yolov5s_640={})
for level in (1, 2, 4, 5):
    inj, att = defaultdict(list), defaultdict(list)
    for exp, kind, d in (('e9mc', 'cell', inj), ('e10cmc', 'pipeline', att)):
        p = R / f'cores{level}/{exp}/run/raw_P1_cpu2.jsonl'
        out['sources'][p.relative_to(R.parents[2]).as_posix()] = hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        for line in p.open(encoding='utf-8'):
            r = json.loads(line)
            if r['kind'] == kind:
                key = f"{r['backend']}|{r['geometry']}|cap{r['cap']}|N{r['n']}" if exp == 'e9mc' else f"{r['backend']}|{r['method'] or 'clean'}"
                d[key].append(r['total_ns'] / 1e6)
    out['injection_yolov8n_320'][f'cores{level}'] = {k: summary(v) for k, v in sorted(inj.items())}
    out['attacks_yolov5s_640'][f'cores{level}'] = {k: summary(v) for k, v in sorted(att.items())}
Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
print('ok')
