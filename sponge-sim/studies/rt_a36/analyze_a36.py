"""Phân tích phiên A36 theo PREREG_RT_A36_20261230. Dùng nguyên `analyse` của rt_deadline/analyze.py; thêm độ nhạy bỏ các đợt có điểm tham chiếu bị cờ (> 3%).
    python -X utf8 studies/rt_a36/analyze_a36.py <run-dir> <out.json> --deadline-ms 200"""
import argparse, importlib.util, json, tempfile
from pathlib import Path
spec = importlib.util.spec_from_file_location('rt_analyze', Path(__file__).resolve().parents[1] / 'rt_deadline/analyze.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run_dir')
    ap.add_argument('out')
    ap.add_argument('--deadline-ms', type=float, required=True)
    a = ap.parse_args()
    rows = [json.loads(x) for x in (Path(a.run_dir) / 'raw.jsonl').open(encoding='utf-8')]
    if rows[-1]['kind'] != 'pin_end' or not all(r['verify']['passed'] for r in rows if 'verify' in r):
        raise SystemExit('phiên chưa chạy hết hoặc ghim lõi hỏng')
    res = rt.analyse(a.run_dir, a.deadline_ms)
    refs = [r for r in rows if r['kind'] == 'reference']
    bad = sorted({r['block'] for r in refs if r['flagged']})
    res['drift'] = dict(blocks=len({r['block'] for r in refs}), flagged_blocks=bad, max_abs_change=max(abs(r['rel_change']) for r in refs), thermal_stops=sum(r['kind'] == 'thermal_stop' for r in rows),
                        max_cpu_c=max(v for r in refs for k, v in r['temps'].items() if k != 'battery'), max_battery_c=max(r['temps'].get('battery', 0) for r in refs))
    keep = [r for r in rows if r['kind'] != 'frame' or r['block'] not in bad]
    n = len({r['image_id'] for r in keep if r['kind'] == 'frame'})
    res['sensitivity_unflagged'] = dict(n_images=n, cells=None)
    if bad and n >= 30:
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / 'raw.jsonl').write_text('\n'.join(map(json.dumps, keep)) + '\n', encoding='utf-8')
            res['sensitivity_unflagged']['cells'] = rt.analyse(t, a.deadline_ms)['cells']
    Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print('trôi:', res['drift'])
    for k, c in res['cells'].items():
        print(f"{k:16s} sạch p50 {c['clean']['p50_ms']:.1f} p99 {c['clean']['p99_ms']:.1f} trễ {c['clean']['dmr']:.2%} kịp={c['meets_deadline_clean']} A/A {c['aa_median_ratio']:.4f}")
        for m, o in c['arms'].items():
            print(f"   {m:13s} N {o['median_nms_input']:.0f} p50 {o['p50_ms']:.1f} p99 {o['p99_ms']:.1f} thêm {o['added_ms']:.1f} ({o['added_ms_ci95'][0]:.1f} đến {o['added_ms_ci95'][1]:.1f}) trễ {o['dmr']:.1%} ({o['dmr_ci95'][0]:.1%} đến {o['dmr_ci95'][1]:.1%}) gây trễ={o['causes_misses']}")


if __name__ == '__main__':
    main()
