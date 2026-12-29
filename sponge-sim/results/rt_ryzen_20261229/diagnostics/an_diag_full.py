"""Đọc bản đầy đủ theo luật trong KE_HOACH_CHAN_DOAN.md. Chậm = dài hơn trung vị CỦA KHỐI quá 5 ms. Fisher hai phía tự viết (không cần scipy)."""
import json, sys, statistics as st
from math import lgamma, exp
from collections import defaultdict
from pathlib import Path
def fisher(a, b, c, d):                                   # [[chậm, không], [chậm, không]]
    lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
    r1, r2, k = a + b, c + d, a + c
    p = lambda x: exp(lc(r1, x) + lc(r2, k - x) - lc(r1 + r2, k))
    p0 = p(a)
    return min(1., sum(q for x in range(max(0, k - r2), min(r1, k) + 1) if (q := p(x)) <= p0 * (1 + 1e-7)))
assert abs(fisher(3, 1, 1, 3) - .4857142857) < 1e-9 and abs(fisher(8, 2, 1, 5) - .0349650350) < 1e-9
def main():
    d, N, S, W = Path(sys.argv[1]), defaultdict(int), defaultdict(int), []
    files = sorted(d.glob('cores*_*.jsonl'))
    assert len(files) == 8, files
    for f in files:
        lv, k, pol = f.stem.split('_')
        R = [json.loads(x) for x in f.open()]; C = [r for r in R if r['kind'] == 'call']; n = R[0]['n']
        assert len(C) == 2 * n and [r['i'] for r in C] == list(range(2 * n)), (f, len(C))
        assert (R[0]['env']['OMP_WAIT_POLICY'] == 'ACTIVE') == (pol == 'ACTIVE') and R[0]['threads'] == int(lv[-1])
        med = st.median(r['total_ns'] for r in C)
        for c in ('ngan', 'dai'):
            v = [r for r in C if r['cond'] == c]; s = [r for r in v if r['total_ns'] > med + 5e6]; t = sorted(r['total_ns'] / 1e6 for r in v)
            N[lv, pol, c] += len(v); S[lv, pol, c] += len(s); W += [(f.stem, c, round((r['total_ns'] - med) / 1e6, 1), round(sum(x[1] for x in r['sched']) / 1e6, 1), round(r['pre_ns'] / 1e6, 1)) for r in s]
            print(f"{f.stem:20s} {c:4s} n={len(v)} nối tiếp trước {st.median(r['serial_ns'] for r in v)/1e6:.2f} ms | p50 {st.median(t):.2f} p99 {t[int(.99*len(t))]:.2f} p99,9 {t[int(.999*len(t))]:.2f} max {t[-1]:.1f} | chậm {len(s)}")
    tot = lambda pol, c, lvs=('cores4', 'cores5'): (sum(S[l, pol, c] for l in lvs), sum(N[l, pol, c] for l in lvs))
    cmp = lambda x, y: fisher(x[0], x[1] - x[0], y[0], y[1] - y[0])
    for lvs in (('cores4', 'cores5'), ('cores4',), ('cores5',)):
        a, b, c, e = (tot(p, k, lvs) for p, k in (('macdinh', 'dai'), ('macdinh', 'ngan'), ('ACTIVE', 'dai'), ('ACTIVE', 'ngan')))
        print('+'.join(lvs), 'mặc định dai', a, 'ngan', b, 'p =', cmp(a, b), '| ACTIVE dai', c, 'ngan', e, 'p so với mặc định =', cmp(c, a))
    a, b, c = tot('macdinh', 'dai'), tot('macdinh', 'ngan'), tot('ACTIVE', 'dai')
    v1, v2 = a[0] / a[1] > b[0] / b[1] and cmp(a, b) < .05, c[0] / c[1] < a[0] / a[1] and cmp(c, a) < .05
    print('ĐỌC THEO LUẬT:', 'ỦNG HỘ' if v1 and v2 else 'thứ tự có ảnh hưởng, cơ chế chưa rõ' if v1 else 'không tái hiện được' if not v2 else 'chỉ vế hai đạt (luật không định trước)')
    print('khung chậm (khối, điều kiện, +ms, chờ CPU ms, co ảnh ms):'); [print('  ', w) for w in W[:80]]
main()
