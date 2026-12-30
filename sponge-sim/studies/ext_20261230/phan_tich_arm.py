"""Kết quả chính có lặp lại trên ARM không? Tính THẲNG từ raw của hai máy bằng cùng một hàm, theo luật P1-P6 của PREREG_EXT_20261230 (ngưỡng lấy nguyên từ bản nháp Pi 5 ngày 29/12).
    python phan_tich_arm.py <thư mục phiên A36> <results/ của Ryzen> <json ra>"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
NB, SEED = 20000, 30121
BE, GEO = ('torch_pure', 'tv_nms', 'tv_batched', 'ultra_native'), ('disjoint', 'dense_cluster', 'mixed')
rng = np.random.default_rng(SEED)
ci = lambda x: [float(v) for v in np.quantile(x, [.025, .975])]


def rows(p, kind):
    p = Path(p)
    p = p if p.is_file() else next(p.glob('raw*.jsonl'))
    return [r for r in map(json.loads, p.open(encoding='utf-8')) if r['kind'] == kind]


def micro(p):
    d = defaultdict(list)
    for r in rows(p, 'micro'):
        d[r['anchors'], r['backend'], r['geometry'], r['nc'], r['cap'], r['n']].append(r['nms_ns'] / 1e6)
    return {k: np.array(v) for k, v in d.items()}


def ratio(a, b):                                       # tỷ số trung vị, bootstrap theo lần lặp
    q = lambda x: np.median(x[rng.integers(0, len(x), (NB // 4, len(x)))], 1)
    return dict(ratio=float(np.median(a) / np.median(b)), ci95=ci(q(a) / q(b)), ms=[float(np.median(a)), float(np.median(b))])


def aa_mde(p, stage):                                  # MDE % của A/A (80% lực, 5% hai phía) trên log tỷ số theo ảnh
    d = defaultdict(list)
    for r in rows(p, 'measure'):
        d[r['image_id'], r['label']].append(r['stages_ns'][stage])
    ids = sorted({k[0] for k in d})
    x = np.array([np.log(np.median(d[i, 'A']) / np.median(d[i, 'B'])) for i in ids])
    return dict(ratio=float(np.exp(x.mean())), mde_pct=float(100 * 2.83 * x.std(ddof=1) / np.sqrt(len(x))), n_images=len(ids), median_ms=float(np.median([v for l in d.values() for v in l]) / 1e6))


def attack(p, n_images=20):
    d = defaultdict(lambda: defaultdict(list))
    for r in rows(p, 'pipeline'):
        for f in ('total_ns', 'nms_in_ns', 'fwd_ns', 'minflt'):
            d[r['image_id'], r['arm'], r['seed'], r['backend']][f].append(r[f])
    m = {k: {f: float(np.median(v)) for f, v in x.items()} for k, x in d.items()}
    ids = list(dict.fromkeys(k[0] for k in m))[:n_images]
    out = {}
    for be in sorted({k[3] for k in m}):
        cl = {i: {f: (m[i, 'clean_a', None, be][f] + m[i, 'clean_b', None, be][f]) / 2 for f in ('total_ns', 'nms_in_ns', 'fwd_ns')} for i in ids}
        aa = np.array([np.log(m[i, 'clean_b', None, be]['total_ns'] / m[i, 'clean_a', None, be]['total_ns']) for i in ids])
        mde = 2.95 * aa.std(ddof=1) / np.sqrt(len(ids))                                    # t gần đúng với 20 ảnh
        for me in ('overload', 'phantom_sponges'):
            T = np.array([[m[i, me, s, be]['total_ns'] for s in range(5)] for i in ids])
            N = np.array([[m[i, me, s, be]['nms_in_ns'] for s in range(5)] for i in ids])
            c, cn = np.array([cl[i]['total_ns'] for i in ids])[:, None], np.array([cl[i]['nms_in_ns'] for i in ids])[:, None]
            i_, s_ = rng.integers(0, len(ids), (NB, len(ids))), rng.integers(0, 5, (NB, 5))
            bt = lambda M: np.concatenate([M[i_[k:k + 500][:, :, None], s_[k:k + 500][:, None, :]].mean((1, 2)) for k in range(0, NB, 500)])
            L, dT, dN = np.log(T / c), (T - c) / 1e6, (N - cn) / 1e6
            r95 = ci(np.exp(bt(L)))
            out[f'{me}|{be}'] = dict(clean_ms=float(c.mean() / 1e6), ratio=float(np.exp(L.mean())), ratio_ci95=r95, added_ms=float(dT.mean()), added_ci95=ci(bt(dT)), added_nms_ms=float(dN.mean()),
                                     nms_share_of_added=float(dN.mean() / dT.mean()), mde_pct=float(100 * mde), above_mde=bool(r95[0] > 1 + mde), clean_nms_share=float((cn / c).mean()))
    return out


def findings(e1, nc1, aa, e10_1, e10_4):
    M, C = micro(e1), micro(nc1)
    out = dict(aa={s: aa_mde(aa, s) for s in ('total', 'forward', 'nms_torch_pure', 'nms_tv_nms')})
    mde = max(out['aa'][s]['mde_pct'] for s in ('nms_torch_pure', 'nms_tv_nms')) / 100
    dose = {f'{b}|{g}': ratio(M[10000, b, g, 80, None, 10000], M[10000, b, g, 80, None, 100]) for b in BE for g in GEO}
    cap = {f'{b}|{g}': ratio(M[10000, b, g, 80, None, 10000], M[10000, b, g, 80, 300, 10000]) for b in BE for g in GEO}
    one = {f'{b}|{g}': ratio(C[10000, b, g, 1, None, 10000], C[10000, b, g, 80, None, 10000]) for b in BE for g in GEO}
    R = [v['ratio'] for v in dose.values()]
    a1, a4 = attack(e10_1), attack(e10_4) if e10_4 else None
    out.update(dose_1e4_over_1e2=dose, uncapped_over_top300=cap, one_class_over_80=one, attack_1core=a1, attack_4core=a4)
    out['P1'] = dict(ok=sum(v['ci95'][0] > 1 + mde for v in dose.values()), of=12, verdict=all(v['ci95'][0] > 1 + mde for v in dose.values()))
    out['P2'] = dict(max=max(R), min=min(R), spread=max(R) / min(R), verdict=max(R) / min(R) >= 100)
    out['P3'] = dict(ok=sum(v['ci95'][0] > 1 for v in cap.values()), of=12, verdict=all(v['ci95'][0] > 1 for v in cap.values()))
    out['P4'] = dict(ratio=one['tv_batched|disjoint']['ratio'], verdict=one['tv_batched|disjoint']['ratio'] > 2)
    share = float(np.median([v['nms_share_of_added'] for v in a1.values()]))
    out['P5'] = dict(above_mde=sum(v['above_mde'] for v in a1.values()), of=6, median_nms_share=share, verdict=sum(v['above_mde'] for v in a1.values()) >= 5 and share >= .8)
    if a4:
        up = sum(a4[k]['ratio'] > a1[k]['ratio'] for k in a1)
        out['P6'] = dict(larger_with_4_cores=up, of=6, verdict=up >= 5)
    return out


def grid_agreement(a, b):                              # mọi ô của lưới E1 có ở cả hai máy
    A, B = micro(a), micro(b)
    k = sorted(set(A) & set(B), key=str)
    x, y = np.log([np.median(A[i]) for i in k]), np.log([np.median(B[i]) for i in k])
    rk = lambda v: np.argsort(np.argsort(v))
    return dict(cells=len(k), spearman=float(np.corrcoef(rk(x), rk(y))[0, 1]), pearson_log=float(np.corrcoef(x, y)[0, 1]), a36_over_ryzen_median=float(np.exp(np.median(x - y))), a36_over_ryzen_p10_p90=[float(v) for v in np.exp(np.quantile(x - y, [.1, .9]))])


if __name__ == '__main__':
    A, R = Path(sys.argv[1]), Path(sys.argv[2])
    mc = R / 'amd_multicore_20261204/full-01'
    ry = findings(R / 'amd_20261124/full-01/e1/run', R / 'amd_20261124/full-01/e1nc1l/run', mc / 'cores1/aa320/run', mc / 'cores1/e10cmc/run', mc / 'cores4/e10cmc/run')
    arm = findings(A / 'e1/run', A / 'e1nc1l/run', A / 'aa320/run', A / 'e10c/run', A / 'e10c_4/run')
    out = dict(ryzen=ry, a36=arm, grid=grid_agreement(A / 'e1/run', R / 'amd_20261124/full-01/e1/run'))
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    for p in ('P1', 'P2', 'P3', 'P4', 'P5', 'P6'):
        print(p, 'Ryzen', ry.get(p), '\n   A36  ', arm.get(p))
    print(out['grid'])
