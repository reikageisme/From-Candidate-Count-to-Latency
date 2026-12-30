"""Phiên đổi chéo bộ cấp phát (alloc_e10r.py). Mỗi file = một tiến trình; D = glibc mặc định, F = cố định.
    python phan_tich_alloc.py <thư mục chứa al_D* al_F*> <json ra> [raw gốc 28/11 để so chuỗi đơn vị, tên bước]"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
MANY = 6000                                            # ranh giới "nhiều page fault", nằm giữa hai mức 0 và khoảng 12 700 đã thấy ngày 28/11


def load(p):
    return [r for r in map(json.loads, open(p, encoding='utf-8')) if r['kind'] == 'pipeline']


def fit(v):
    x, y = np.array([r['minflt'] for r in v]) / 1000, np.array([r['total_ns'] for r in v]) / 1e6
    if x.std() < 1e-9:
        return None
    s, c = np.polyfit(x, y, 1)
    return dict(ms_per_1000_faults=float(s), intercept_ms=float(c), r=float(np.corrcoef(x, y)[0, 1]), n=len(v))


def one(p):
    P = [r for r in load(p) if r['backend'] == 'tv_nms']
    c, a = [r for r in P if r['method'] is None], [r for r in P if r['method']]
    med = lambda v, f: float(np.median([r[f] for r in v]))
    many = lambda v: float(np.mean([r['minflt'] > MANY for r in v]))
    return dict(clean_faults=med(c, 'minflt'), attack_faults=med(a, 'minflt'), clean_many=many(c), attack_many=many(a), mean_fault_difference_attack_minus_clean=float(np.mean([r['minflt'] for r in a]) - np.mean([r['minflt'] for r in c])),
                clean_ms=med(c, 'total_ns') / 1e6, attack_ms=med(a, 'total_ns') / 1e6, clean_mean_ms=float(np.mean([r['total_ns'] for r in c]) / 1e6), attack_mean_ms=float(np.mean([r['total_ns'] for r in a]) / 1e6)), P


def units(P):
    u = {}
    for r in P:
        u.setdefault((r['image_id'], r['arm'], r['seed']), []).append(r['minflt'])
    return [(k, float(np.median(v))) for k, v in u.items()]


if __name__ == '__main__':
    root, out = Path(sys.argv[1]), dict(processes={})
    pool = defaultdict(list)
    for d in sorted(root.glob('al_*')):
        if not (d / 'DONE').exists():
            continue
        s, P = one(next((d / 'run').glob('raw*.jsonl')))
        g = d.name[3]
        s['fit_clean'] = fit([r for r in P if r['method'] is None])
        out['processes'][d.name] = s
        pool[g] += [dict(r, proc=d.name) for r in P]
    D, F = [v for k, v in out['processes'].items() if k[3] == 'D'], [v for k, v in out['processes'].items() if k[3] == 'F']
    f = fit([r for r in pool['D'] if r['method'] is None])
    out['law_clean_default'] = f
    sg = [np.sign(p['mean_fault_difference_attack_minus_clean']) for p in D]
    out['direction'] = dict(more_faults_on_attack=int(sum(x > 0 for x in sg)), more_faults_on_clean=int(sum(x < 0 for x in sg)), of=len(D))
    adj = [(p['attack_mean_ms'] - p['clean_mean_ms'], p['attack_mean_ms'] - p['clean_mean_ms'] - f['ms_per_1000_faults'] * p['mean_fault_difference_attack_minus_clean'] / 1000) for p in D] if f else []
    fx = [p['attack_mean_ms'] - p['clean_mean_ms'] for p in F]
    q = lambda x: None if not x else dict(mean=float(np.mean(x)), sd=float(np.std(x, ddof=1)) if len(x) > 1 else None, min=float(min(x)), max=float(max(x)))
    out['attack_effect_ms'] = dict(default_raw=q([a for a, _ in adj]), default_adjusted_for_faults=q([b for _, b in adj]), fixed=q(fx), fixed_calls_with_faults=float(np.mean([r["minflt"] > 100 for r in pool["F"]])) if pool["F"] else None)
    if len(sys.argv) > 4:
        old = {k: v for k, v in units([r for r in load(sys.argv[3]) if r['backend'] == 'tv_nms'])}
        out['same_order_as_28_11'] = {}
        for name in sys.argv[4:]:
            new = units([r for r in pool[name[3]] if r['proc'] == name])
            out['same_order_as_28_11'][name] = dict(units=len(new), same_level=sum((v > MANY) == (old[k] > MANY) for k, v in new), detail=[[k[1], k[2], old[k], v] for k, v in new])
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    for k, v in out['processes'].items():
        print(k, {a: round(b, 2) for a, b in v.items() if isinstance(b, float)})
    print({k: v for k, v in out.items() if k not in ('processes', 'same_order_as_28_11')})
    print({k: (v['same_level'], v['units']) for k, v in out.get('same_order_as_28_11', {}).items()})
