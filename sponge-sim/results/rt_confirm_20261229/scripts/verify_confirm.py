"""Tính lại độc lập các ước lượng điểm của phiên xác nhận từ raw, không dùng hàm nào của analyze.py / analyze_confirm.py. argv: <phiên> <thư mục phân tích>. Viết trước khi có dữ liệu."""
import json, statistics as st, sys
from collections import defaultdict
from pathlib import Path
R, A = Path(sys.argv[1]), Path(sys.argv[2]); D = 1000 / 30; n = bad = 0
def q(v, p):                                                      # phân vị nội suy tuyến tính
    v = sorted(v); k = (len(v) - 1) * p; i = int(k); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)
def eq(name, a, b, tol=1e-9):
    global n, bad
    n += 1
    if abs(a - b) > tol * max(1, abs(a), abs(b)): bad += 1; print('LỆCH', name, a, b)
miss = {}
for lv in (5, 4):
    for env in ('yen', 'thuong'):
        T, X = defaultdict(lambda: defaultdict(list)), defaultdict(list); runs = sorted((R / f'cores{lv}').glob(f'*_{env}')); assert len(runs) == 2, runs
        for r in runs:
            for l in (r / 'run/raw.jsonl').open(encoding='utf-8'):
                d = json.loads(l)
                if d['kind'] == 'frame':
                    c = f"{d['backend']}|{d['cap']}"; T[c, d['arm']][d['image_id']].append(d['total_ns']); X[c].append(('clean' if d['arm_kind'] == 'clean' else d['arm'], d['total_ns'] - d['nms_ns']))
        J = json.loads((A / f'cores{lv}_{env}.json').read_text(encoding='utf-8'))
        for c, cell in J['cells'].items():
            cl = {i: T[c, 'clean_a'][i] + T[c, 'clean_b'][i] for i in T[c, 'clean_a']}; med_c = {i: (st.median(T[c, 'clean_a'][i]) + st.median(T[c, 'clean_b'][i])) / 2 for i in cl}
            m = st.median(x for _, x in X[c])
            for a in ('clean', 'overload_img', 'inject_max'):
                S = cl if a == 'clean' else T[c, a]; o = cell['clean'] if a == 'clean' else cell['arms'][a]; al = [x / 1e6 for v in S.values() for x in v]; tag = f'{lv}{env} {c} {a}'
                eq(tag + ' n', len(al), o['n_frames'])
                for p in (50, 95, 99): eq(f'{tag} p{p}', q(al, p / 100), o[f'p{p}_ms'])
                pm = {i: sum(x / 1e6 > D for x in v) / len(v) for i, v in S.items()}; miss[lv, env, c, a] = pm; eq(tag + ' dmr', st.mean(pm.values()), o['dmr'])
                if a != 'clean': eq(tag + ' thêm', st.mean((st.median(S[i]) - med_c[i]) / 1e6 for i in S), o['added_ms'])
                s = [x for k, x in X[c] if k == a]; eq(tag + ' chậm', sum(x > m + 5e6 for x in s), J['stalls'][f'{c}|{a}']['stalls']); eq(tag + ' p99,9', q(al, .999), J['stalls'][f'{c}|{a}']['p999_ms'])
Z = json.loads((A / 'summary.json').read_text(encoding='utf-8'))
for k, v in Z['env_difference'].items():
    lv, c, cap, a = k.split('|'); y, t = (miss[int(lv[-1]), e, f'{c}|{cap}', a] for e in ('yen', 'thuong')); eq(k, st.mean(t[i] - y[i] for i in y), v['diff'])
G = defaultdict(lambda: defaultdict(list))
for p in sorted((R / 'alloc').glob('p*.jsonl')):
    U = defaultdict(list)
    for l in p.open(encoding='utf-8'):
        d = json.loads(l)
        if d['kind'] == 'frame': U[d['arm_kind'], d['image_id'], d['arm'], d['seed']].append(d['total_ns'] / 1e6)
    g = {k: st.mean(st.median(v) for u, v in U.items() if u[0] == k) for k in ('clean', 'clean_reuse', 'attack')}
    for k, v in (('reuse_minus_copy', g['clean_reuse'] - g['clean']), ('attack_minus_copy', g['attack'] - g['clean']), ('attack_minus_reuse', g['attack'] - g['clean_reuse'])): G[p.stem[-1]][k].append(v)
for g, x in G.items():
    for k, v in x.items(): eq(f'{g} {k}', st.mean(v), Z['alloc'][g][k]['mean']); eq(f'{g} {k} sd', st.stdev(v), Z['alloc'][g][k]['sd_between_processes']); eq(f'{g} {k} >1', sum(y > 1 for y in v), Z['alloc'][g][k]['n_above_1ms'])
print(f'{n - bad}/{n} giá trị khớp'); sys.exit(bool(bad))
