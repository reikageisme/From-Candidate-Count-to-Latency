"""Phân tích phiên xác nhận theo PREREG_RT_CONFIRM_20261229. Chỉ cần numpy. Dùng nguyên `analyse` của rt_deadline/analyze.py (cùng luật, cùng bootstrap) trên raw gộp hai lượt.
    python -X utf8 studies/rt_confirm/analyze_confirm.py <thư mục phiên> <thư mục ra mới>"""
import importlib.util, json, sys, tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location('rt_analyze', Path(__file__).resolve().parents[1] / 'rt_deadline/analyze.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
DEADLINE, STALL_MS, SEED = 1000 / 30, 5., 29123
FIXED = ('overload_img', 'inject_max')


def boot(x, rng):                                      # x [ảnh hoặc tiến trình]
    x = np.asarray(x, float)
    return rt.ci(x[rng.integers(0, len(x), (rt.N_BOOT, len(x)))].mean(1))


def stream(root, lv, env, out):
    runs = sorted((root / f'cores{lv}').glob(f'*_{env}'))
    if not runs or not all((r / 'DONE').exists() for r in runs):
        raise SystemExit(f'thiếu lượt: cores{lv} {env}')
    with tempfile.TemporaryDirectory() as t:
        with (Path(t) / 'raw.jsonl').open('w', encoding='utf-8') as f:
            for r in runs:
                f.write((r / 'run/raw.jsonl').read_text(encoding='utf-8'))
        res = rt.analyse(t, DEADLINE)
        frames, _ = rt.load(t)
    res['run_dir'] = [str(r.relative_to(root)) for r in runs]
    med, by, stall, per_img = defaultdict(list), defaultdict(list), {}, defaultdict(lambda: defaultdict(list))
    for r in frames:
        med[r['backend'], r['cap']].append(r['total_ns'] - r['nms_ns'])
    med = {k: float(np.median(v)) for k, v in med.items()}
    for r in frames:
        k = (f"{r['backend']}|{r['cap']}", 'clean' if r['arm_kind'] == 'clean' else r['arm'])
        by[k].append(r['total_ns'] - r['nms_ns'] > med[r['backend'], r['cap']] + STALL_MS * 1e6)
        per_img[k][r['image_id']].append(r['total_ns'] / 1e6)
    res['stalls'] = {f'{c}|{a}': dict(n=len(v), stalls=int(sum(v)), p999_ms=float(np.quantile(np.concatenate(list(per_img[c, a].values())), .999))) for (c, a), v in by.items()}
    (out / f'cores{lv}_{env}.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    return res, per_img


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=False)
    rng, summary = np.random.default_rng(SEED), dict(env_difference={}, alloc={})
    for lv in (5, 4):
        q, qi = stream(root, lv, 'yen', out)
        o, oi = stream(root, lv, 'thuong', out)
        for k in qi:                                   # THƯỜNG trừ YÊN, ghép cặp theo ảnh
            miss = lambda d: np.array([(np.array(d[k][i]) > DEADLINE).mean() for i in sorted(qi[k])])
            diff = miss(oi) - miss(qi)
            summary['env_difference'][f'cores{lv}|{k[0]}|{k[1]}'] = dict(dmr_yen=float(miss(qi).mean()), dmr_thuong=float(miss(oi).mean()), diff=float(diff.mean()), diff_ci95=boot(diff, rng))
        for env, r in (('yen', q), ('thuong', o)):
            for c, v in r['cells'].items():
                print(f"cores{lv} {env:6s} {c:18s} sạch p99 {v['clean']['p99_ms']:.1f} trễ {v['clean']['dmr']:.2%} | " + ' | '.join(
                    f"{a} p50 {v['arms'][a]['p50_ms']:.1f} p99 {v['arms'][a]['p99_ms']:.1f} trễ {v['arms'][a]['dmr']:.2%} ({v['arms'][a]['dmr_ci95'][0]:.2%} đến {v['arms'][a]['dmr_ci95'][1]:.2%}) gây trễ={v['arms'][a]['causes_misses']}" for a in FIXED))
    procs = []
    for p in sorted((root / 'alloc').glob('p*.jsonl')):
        rows = [json.loads(x) for x in p.open(encoding='utf-8')]
        if rows[-1]['kind'] != 'done':
            raise SystemExit(f'tiến trình chưa xong: {p.name}')
        t, f = defaultdict(list), defaultdict(list)
        for r in rows:
            if r['kind'] == 'frame':
                g = 'attack' if r['arm_kind'] == 'attack' else r['arm_kind']
                t[r['image_id'], g, r['arm'], r['seed']].append(r['total_ns'] / 1e6)
                f[g].append(r['minflt'])
        m = {g: float(np.mean([np.median(v) for k, v in t.items() if k[1] == g])) for g in ('clean', 'clean_reuse', 'attack')}
        ab = {a: float(np.mean([np.median(v) for k, v in t.items() if k[2] == a])) for a in ('clean_a', 'clean_b')}
        procs.append(dict(file=p.name, glibc=p.stem[-1], ms=m, minflt={g: float(np.mean(v)) for g, v in f.items()}, reuse_minus_copy=m['clean_reuse'] - m['clean'], attack_minus_copy=m['attack'] - m['clean'],
                          attack_minus_reuse=m['attack'] - m['clean_reuse'], aa=ab['clean_a'] - ab['clean_b']))
    for g in ('D', 'F'):
        x = [p for p in procs if p['glibc'] == g]
        s = dict(n_processes=len(x))
        for k in ('reuse_minus_copy', 'attack_minus_copy', 'attack_minus_reuse', 'aa'):
            v = np.array([p[k] for p in x])
            s[k] = dict(mean=float(v.mean()), ci95=boot(v, rng), sd_between_processes=float(v.std(ddof=1)) if len(v) > 1 else None, min=float(v.min()), max=float(v.max()), n_above_1ms=int((v > 1).sum()), n_below_minus_1ms=int((v < -1).sum()))
        summary['alloc'][g] = s
        print('alloc', g, json.dumps(s))
    summary['processes'] = procs
    (out / 'summary.json').write_text(json.dumps(summary, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
