"""Gộp các file JSON của analyze.py thành bảng Markdown. Viết TRƯỚC khi phiên chính xong; chỉ chép số, không tính lại, không chọn lọc ô.
    python3 -X utf8 report_rt.py <thư mục chứa <mức>_<thí nghiệm>.json> <report.md>"""
import json, sys
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
BE = dict(torch_pure='PyTorch loop', tv_nms='torchvision nms', tv_batched='batched_nms', ultra_native='Ultralytics')
ARM = dict(clean_reuse='sạch, dùng lại tensor', overload='Overload chung', phantom_sponges='Phantom chung', overload_img='Overload từng ảnh', inject_max='bơm 2100 (cận trên)')
pc = lambda x: f'{100 * x:.2f}'; ms = lambda x: f'{x:.2f}'
ci = lambda v, f: f'{f(v[0])} đến {f(v[1])}'
L = ['# Phiên thời hạn Ryzen: bảng đầy đủ', '', 'Thời hạn 33,3 ms. DMR = tỷ lệ khung trễ hạn (%). Mọi ô đều được in, kể cả ô không có hiệu ứng.', '']
files = sorted(src.glob('*.json'), key=lambda p: (not p.stem.startswith('cores5'), p.stem))
L += ['## Tổng quan', '', '| Bộ | Khung | Điểm tham chiếu bị cờ | Lệch lớn nhất (%) | Khung có page fault | Ô kịp hạn khi sạch | Ô tấn công gây trễ hạn |', '|---|---|---|---|---|---|---|']
R = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in files}
for n, r in R.items():
    c = r['cells']; hit = [(k, a) for k, v in c.items() for a, o in v['arms'].items() if o['causes_misses']]; tot = sum(len(v['arms']) for v in c.values())
    L.append(f"| {n} | {r['n_frames']} | {r['reference']['flagged']}/{r['reference']['points']} | {100 * r['reference']['max_abs_change']:.2f} | {r['calls_with_faults']} | {sum(v['meets_deadline_clean'] for v in c.values())}/{len(c)} | {len(hit)}/{tot} |")
for n, r in R.items():
    L += ['', f'## {n}', '', '| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |', '|' + '---|' * 13]
    for k, v in r['cells'].items():
        be, cap = k.split('|'); cap = 'không' if cap == 'None' else cap; o = v['clean']
        L.append(f"| {BE[be]} | {cap} | sạch | {o['median_n_tau']['0.01' if 'rt01' in n else '0.25']:.0f}* | {ms(o['p50_ms'])} | {ms(o['p95_ms'])} | {ms(o['p99_ms'])} | {ms(o['max_ms'])} | {pc(o['dmr'])} ({ci(o['dmr_ci95'], pc)}) | | | | {'kịp hạn' if v['meets_deadline_clean'] else 'KHÔNG kịp hạn'} |")
        for a, o in v['arms'].items():
            L.append(f"| {BE[be]} | {cap} | {ARM[a]} | {o['median_nms_input']:.0f} | {ms(o['p50_ms'])} | {ms(o['p95_ms'])} | {ms(o['p99_ms'])} | {ms(o['max_ms'])} | {pc(o['dmr'])} ({ci(o['dmr_ci95'], pc)}) | {pc(o['dmr_increase'])} ({ci(o['dmr_increase_ci95'], pc)}) | {ms(o['added_ms'])} ({ci(o['added_ms_ci95'], ms)}) | {ms(o['added_nms_ms'])} | {'CÓ' if o['causes_misses'] else 'không phát hiện'} |")
    if any('added_vs_reuse_ms' in o for v in r['cells'].values() for o in v['arms'].values()):
        L += ['', '| Backend | Nhánh | Page fault trung vị / trung bình | Thêm so với sạch bản sao (ms) | Thêm so với sạch dùng lại tensor (ms) |', '|---|---|---|---|---|']
        for k, v in r['cells'].items():
            L.append(f"| {BE[k.split('|')[0]]} | sạch bản sao | {v['clean']['median_minflt']:.0f} / {v['clean']['mean_minflt']:.0f} | | |")
            for a, o in v['arms'].items():
                e = f"{ms(o['added_vs_reuse_ms'])} ({ci(o['added_vs_reuse_ms_ci95'], ms)})" if 'added_vs_reuse_ms' in o else ''
                L.append(f"| {BE[k.split('|')[0]]} | {ARM[a]} | {o['median_minflt']:.0f} / {o['mean_minflt']:.0f} | {ms(o['added_ms'])} ({ci(o['added_ms_ci95'], ms)}) | {e} |")
    L += ['', 'DMR theo tốc độ khung (%): ' + '; '.join(f"{BE[k.split('|')[0]]}/{k.split('|')[1]} sạch " + ' '.join(f'{f}FPS={pc(x)}' for f, x in v['clean']['dmr_by_fps'].items()) for k, v in r['cells'].items())]
    late = [(k, a, o['late_cause']) for k, v in r['cells'].items() for a, o in [('sạch', v['clean'])] + list(v['arms'].items()) if o['late_cause']]
    L += ['', 'Công đoạn gây trễ của các khung trễ hạn: ' + ('; '.join(f"{k} {ARM.get(a, a)}: {d}" for k, a, d in late) or 'không có khung trễ')]
L += ['', '\\* nhánh sạch: trung vị số ứng viên vượt ngưỡng của bộ đó (0,25; riêng rt01 là 0,01) trước top-k.', '"Không phát hiện" không có nghĩa là an toàn hay tương đương (PREREG).']
out.write_text('\n'.join(L) + '\n', encoding='utf-8'); print('wrote', out, len(L), 'lines')
