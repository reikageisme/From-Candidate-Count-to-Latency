"""Phân tích phiên thời hạn thực (run.py). Chỉ cần numpy. Quy tắc đọc kết quả nằm trong PREREG; file này commit TRƯỚC tag.

    python -X utf8 studies/rt_deadline/analyze.py <run-dir> <out.json> [--deadline-ms 33.3333]

Đơn vị: một khung = một lần gọi có bấm giờ. DMR = tỷ lệ khung có total_ns > thời hạn. KTC 95% bootstrap percentile: nhánh tấn công rút lại
ảnh và seed (hai tầng), nhánh sạch rút lại ảnh. Mọi lần đo đều tính, không loại điểm ngoại lai.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

FPS = (60, 30, 25, 20, 15, 10, 5)
STAGES = ('pre_ns', 'fwd_ns', 'dec_ns', 'flt_ns', 'nms_ns')
N_BOOT, N_BOOT_Q, SEED = 20000, 2000, 29122
RULE = dict(clean_max_dmr=.01, min_increase=.01)      # đạt hạn khi sạch: DMR sạch <= 1%; tấn công gây trễ hạn: cận dưới 95% của mức tăng > 1 điểm %


def load(run_dir):
    rows = [json.loads(line) for line in (Path(run_dir) / 'raw.jsonl').open(encoding='utf-8')]
    return [r for r in rows if r['kind'] == 'frame'], [r for r in rows if r['kind'] != 'frame']


def ci(x):
    return [float(v) for v in np.quantile(x, [.025, .975])]


def boot_mean(m, rng):                                 # m [ảnh, seed]; một cột = chỉ rút ảnh
    m = np.asarray(m, float)
    ni, ns = m.shape
    out = np.empty(N_BOOT)
    for lo in range(0, N_BOOT, 500):
        n = min(500, N_BOOT - lo)
        i, s = rng.integers(0, ni, (n, ni)), rng.integers(0, ns, (n, ns))
        out[lo:lo + n] = m[i[:, :, None], s[:, None, :]].mean((1, 2))
    return ci(out)


def boot_quantiles(cube, qs, rng):                     # cube [ảnh, seed, lần lặp]
    ni, ns, _ = cube.shape
    out = np.empty((N_BOOT_Q, len(qs)))
    for b in range(N_BOOT_Q):
        out[b] = np.quantile(cube[rng.integers(0, ni, ni)][:, rng.integers(0, ns, ns)], qs)
    return [ci(out[:, j]) for j in range(len(qs))]


def cube(rows, arms, images, key='total_ns'):
    """[ảnh, nhánh, lần lặp] tính bằng ms; dừng nếu thiếu ô để không âm thầm bỏ dữ liệu."""
    d = defaultdict(list)
    for r in rows:
        d[(r['image_id'], r['arm'], r['seed'])].append(r[key] / 1e6)
    sizes = {len(d[(i, *a)]) for i in images for a in arms}
    if len(sizes) != 1 or 0 in sizes:
        raise SystemExit(f'thiếu khung: số lần lặp theo ô = {sorted(sizes)}')
    return np.array([[d[(i, *a)] for a in arms] for i in images])


def describe(c, deadline, rng):
    qs = (.5, .95, .99)
    q, qc = np.quantile(c, qs), boot_quantiles(c, qs, rng)
    miss = (c > deadline).mean(2)
    return dict(n_frames=int(c.size), **{f'p{int(100 * p)}_ms': float(v) for p, v in zip(qs, q)}, **{f'p{int(100 * p)}_ci95': v for p, v in zip(qs, qc)},
                max_ms=float(c.max()), dmr=float(miss.mean()), dmr_ci95=boot_mean(miss, rng), dmr_by_fps={str(f): float((c > 1000 / f).mean()) for f in FPS})


def pooled(c):
    """Gộp hai bản của cùng một nhánh (a, b) thành các lần lặp: chúng không phải seed nên bootstrap chỉ rút lại ảnh, đúng như PREREG."""
    return c.reshape(c.shape[0], 1, -1)


def late_cause(rows, deadline, clean_med):
    """Với mỗi khung trễ hạn: công đoạn vượt trung vị sạch nhiều nhất. Mô tả, để tách trễ do NMS với trễ do hệ điều hành / luồng."""
    n = defaultdict(int)
    for r in rows:
        if r['total_ns'] / 1e6 > deadline:
            n[max(STAGES, key=lambda s: r[s] - clean_med[s])[:-3]] += 1
    return dict(n)


def analyse(run_dir, deadline):
    frames, other = load(run_dir)
    rng = np.random.default_rng(SEED)
    images = sorted({r['image_id'] for r in frames})
    clean_arms = [('clean_a', None), ('clean_b', None)]
    reuse = [('reuse_a', None), ('reuse_b', None)] if any(r['arm'] == 'reuse_a' for r in frames) else None
    methods = sorted({r['method'] for r in frames if r['method']})
    has_inject = any(r['arm'] == 'inject_max' for r in frames)
    conds = sorted({(r['backend'], r['cap']) for r in frames}, key=str)
    by = defaultdict(list)
    for r in frames:
        by[(r['backend'], r['cap'], r['arm'])].append(r)
    cells = {}
    for be, cap in conds:
        get = lambda arms: [r for a in dict.fromkeys(x[0] for x in arms) for r in by[(be, cap, a)]]
        cr = get(clean_arms)
        cc = cube(cr, clean_arms, images)
        med = {s: float(np.median([r[s] for r in cr])) for s in STAGES}
        cell = dict(clean=describe(pooled(cc), deadline, rng), clean_stage_median_ms={s[:-3]: v / 1e6 for s, v in med.items()})
        cell['clean']['late_cause'] = late_cause(cr, deadline, med)
        cell['meets_deadline_clean'] = cell['clean']['dmr'] <= RULE['clean_max_dmr']
        d = np.log(np.median(cc[:, 0], 1) / np.median(cc[:, 1], 1))
        cell['aa_median_ratio'] = float(np.exp(d.mean()))
        cell['aa_dmr_difference'] = float((cc[:, 0] > deadline).mean() - (cc[:, 1] > deadline).mean())
        miss_c, med_c = (cc > deadline).mean((1, 2)), np.median(cc, 2).mean(1)
        reuse_med = np.median(cube(get(reuse), reuse, images), 2).mean(1) if reuse else None
        cell['arms'] = {}
        groups = [(m, sorted({(r['arm'], r['seed']) for r in frames if r['method'] == m}, key=str)) for m in methods]
        groups += [('inject_max', [('inject_max', None)])] if has_inject else []
        groups += [('clean_reuse', reuse)] if reuse else []
        for name, arms in groups:
            ar = get(arms)
            ac = cube(ar, arms, images)
            out = describe(pooled(ac) if name == 'clean_reuse' else ac, deadline, rng)
            inc = (ac > deadline).mean(2) - miss_c[:, None]
            lo, hi = boot_mean(inc, rng)
            dt = np.median(ac, 2) - med_c[:, None]
            if name == 'clean_reuse':                 # hai bản a, b không phải seed: chỉ rút lại ảnh
                inc, dt = inc.mean(1, keepdims=True), dt.mean(1, keepdims=True)
                lo, hi = boot_mean(inc, rng)
            elif reuse:                               # kiểm allocator: thời gian thêm so với nhánh sạch KIỂU CŨ (dùng lại tensor)
                dr = np.median(ac, 2) - reuse_med[:, None]
                out.update(added_vs_reuse_ms=float(dr.mean()), added_vs_reuse_ms_ci95=boot_mean(dr, rng))
            nc = cube(ar, arms, images, 'nms_ns')
            nclean = np.median(cube(cr, clean_arms, images, 'nms_ns'), 2).mean(1)
            out.update(dmr_increase=float(inc.mean()), dmr_increase_ci95=[lo, hi], added_ms=float(dt.mean()), added_ms_ci95=boot_mean(dt, rng),
                       added_nms_ms=float((np.median(nc, 2) - nclean[:, None]).mean()),
                       median_nms_input=float(np.median([r['nms_input'] for r in ar])), median_n_tau={t: float(np.median([r['n_by_tau'][t] for r in ar])) for t in ('0.01', '0.25')},
                       median_n_classes=float(np.median([r['n_classes'] for r in ar])), late_cause=late_cause(ar, deadline, med),
                       median_minflt=float(np.median([r['minflt'] for r in ar])), mean_minflt=float(np.mean([r['minflt'] for r in ar])),
                       causes_misses=bool(cell['meets_deadline_clean'] and lo > RULE['min_increase']))
            cell['arms'][name] = out
        cell['clean']['median_minflt'], cell['clean']['mean_minflt'] = float(np.median([r['minflt'] for r in cr])), float(np.mean([r['minflt'] for r in cr]))
        cell['clean']['median_n_tau'] = {t: float(np.median([r['n_by_tau'][t] for r in cr])) for t in ('0.01', '0.25')}
        cells[f'{be}|{cap}'] = cell
    refs = [r for r in other if r['kind'] == 'reference']
    return dict(run_dir=str(run_dir), deadline_ms=deadline, n_images=len(images), rule=RULE, boot=dict(mean=N_BOOT, quantile=N_BOOT_Q, seed=SEED),
                reference=dict(points=len(refs), flagged=sum(r['flagged'] for r in refs), max_abs_change=max(abs(r['rel_change']) for r in refs)),
                calls_with_faults=sum(r['minflt'] > 0 for r in frames), n_frames=len(frames), cells=cells)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run_dir')
    ap.add_argument('out')
    ap.add_argument('--deadline-ms', type=float, default=1000 / 30)
    a = ap.parse_args()
    res = analyse(a.run_dir, a.deadline_ms)
    Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    for k, c in res['cells'].items():
        print(f"{k:20s} sạch p50 {c['clean']['p50_ms']:.1f} p95 {c['clean']['p95_ms']:.1f} p99 {c['clean']['p99_ms']:.1f} trễ {c['clean']['dmr']:.1%} kịp={c['meets_deadline_clean']}")
        for n, o in c['arms'].items():
            print(f"   {n:16s} N {o['median_nms_input']:.0f} p50 {o['p50_ms']:.1f} p95 {o['p95_ms']:.1f} p99 {o['p99_ms']:.1f} trễ {o['dmr']:.1%} "
                  f"(+{o['dmr_increase']:.1%}, {o['dmr_increase_ci95'][0]:.1%} đến {o['dmr_increase_ci95'][1]:.1%}) gây trễ={o['causes_misses']}")


if __name__ == '__main__':
    main()
