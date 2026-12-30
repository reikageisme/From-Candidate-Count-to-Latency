"""Phiên kiểm ngưỡng cap (PREREG_CAP_20261230). Gộp hai lượt, dùng nguyên `analyse` của rt_deadline/analyze.py (cùng luật, cùng bootstrap).
    python phan_tich_cap.py <thư mục phiên> <json ra>"""
import importlib.util, json, sys, tempfile
from pathlib import Path
spec = importlib.util.spec_from_file_location('rt_analyze', Path(__file__).resolve().parents[1] / 'rt_deadline/analyze.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
HAN = 1000 / 30
C50 = dict(cap5=176, cap4=156)                         # dự báo, chốt trước khi đo


def c50(x):                                            # nội suy tuyến tính giữa hai mức cap kẹp mốc 50%
    x = sorted(x)
    for (a, p), (b, q) in zip(x, x[1:]):
        if p < .5 <= q:
            return a + (.5 - p) / (q - p) * (b - a)
    return None


root, out = Path(sys.argv[1]), {}
for g in ('cap5', 'cap4', 'capv5'):
    runs = [root / f'{g}_{i}' for i in (1, 2)]
    if not all((r / 'DONE').exists() for r in runs):
        raise SystemExit(f'thiếu lượt {g}')
    with tempfile.TemporaryDirectory() as t:
        with (Path(t) / 'raw.jsonl').open('w', encoding='utf-8') as f:
            for r in runs:
                f.write((r / 'run/raw.jsonl').read_text(encoding='utf-8'))
        res = rt.analyse(t, HAN)
    res['run_dir'] = [r.name for r in runs]
    if g in C50:
        m = c50([(int(k.split('|')[1]), c['arms']['inject_max']['dmr']) for k, c in res['cells'].items() if k.startswith('torch_pure')])
        res['c50'] = dict(du_bao=C50[g], do=m, lech_pct=None if m is None else 100 * (m / C50[g] - 1), dat=bool(m is not None and abs(m / C50[g] - 1) <= .05))
        print(g, res['c50'])
    out[g] = res
    for k, c in sorted(res['cells'].items()):
        print(f"{g} {k:16s} sạch trễ {c['clean']['dmr']:.2%} p99 {c['clean']['p99_ms']:.1f} | " + ' | '.join(f"{a} p99 {v['p99_ms']:.1f} trễ {v['dmr']:.2%} ({v['dmr_ci95'][0]:.2%} đến {v['dmr_ci95'][1]:.2%}) gây trễ={v['causes_misses']}" for a, v in c['arms'].items()))
Path(sys.argv[2]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
