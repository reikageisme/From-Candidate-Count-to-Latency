"""Camera giả lập (stream_ext.py --mode paced). Khung HỎNG = bị bỏ, hoặc xử lý xong muộn hơn một chu kỳ sau khi đến. Đơn vị bootstrap = vòng (mỗi vòng một dòng 100 khung cho mỗi ô).
    python phan_tich_paced.py <json ra> <run-dir> [<run-dir> ...]"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
NB, SEED = 20000, 30122


def main():
    rng, F, S = np.random.default_rng(SEED), defaultdict(list), {}
    for n, d in enumerate(sys.argv[2:]):
        for r in map(json.loads, open(Path(d) / 'raw.jsonl', encoding='utf-8')):
            if r['kind'] in ('paced', 'stream_end'):
                k = (r['backend'], r['cap'], r['arm'], (n, r['round']))
                if r['kind'] == 'paced':
                    F[k].append(r)
                else:
                    S[k] = r
    out, conds = {}, sorted({k[:2] for k in S}, key=str)
    for be, cap in conds:
        cell = {}
        for arm in ('clean_a', 'overload_img', 'inject_max'):
            ks = [k for k in S if k[:3] == (be, cap, arm)]
            if not ks:
                continue
            bad, drop, resp = [], [], []
            for k in sorted(ks):
                fr, n = F[k], S[k]['arrived']
                ok = sum(r['end_ns'] - r['arrival_ns'] <= r['period_ns'] for r in fr)
                bad.append(1 - ok / n)
                drop.append(1 - len(fr) / n)
                resp += [(r['end_ns'] - r['arrival_ns']) / 1e6 for r in fr]
            cell[arm] = dict(streams=len(ks), frames=sum(S[k]['arrived'] for k in ks), bad=bad, dropped=drop, resp=resp)
        c = np.array(cell['clean_a']['bad'])
        for arm, v in cell.items():
            b = np.array(v['bad'])
            i, j = rng.integers(0, len(b), (NB, len(b))), rng.integers(0, len(c), (NB, len(c)))
            inc = np.quantile(b[i].mean(1) - c[j].mean(1), [.025, .975])
            q = np.quantile(v['resp'], [.5, .95, .99])
            out[f'{be}|{cap}|{arm}'] = dict(streams=v['streams'], frames=v['frames'], bad_pct=float(100 * b.mean()), bad_ci95=[float(100 * x) for x in np.quantile(b[i].mean(1), [.025, .975])], dropped_pct=float(100 * np.mean(v['dropped'])),
                                            increase_pct=float(100 * (b.mean() - c.mean())), increase_ci95=[float(100 * x) for x in inc], response_p50_p95_p99_ms=[float(x) for x in q], on_time_clean=bool(c.mean() <= .01),
                                            causes_bad_frames=bool(arm != 'clean_a' and c.mean() <= .01 and inc[0] > .01))
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    for k, v in out.items():
        print(f"{k:36s} hỏng {v['bad_pct']:.2f}% [{v['bad_ci95'][0]:.2f}; {v['bad_ci95'][1]:.2f}] bỏ {v['dropped_pct']:.2f}% p99 {v['response_p50_p95_p99_ms'][2]:.1f} ms gây hỏng={v['causes_bad_frames']}")


if __name__ == '__main__':
    main()
