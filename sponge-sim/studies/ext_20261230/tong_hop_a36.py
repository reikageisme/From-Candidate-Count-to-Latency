"""Tổng hợp phiên ARM theo mục 7 và 8 của DEVIATIONS_ARM_A36_20261230. Gọi nguyên các hàm đã gắn tag trong phan_tich_arm.py, không đổi ngưỡng.
    python tong_hop_a36.py <thư mục chứa a36-full-02 và a36-full-03 đã giải nén> <results/ của Ryzen> <thư mục ra>
chinh.json = bước hợp lệ (P1-P5); do_nhay.json = cùng phép tính trên các bước bị loại của a36-full-02; p6_tham_do.json = 19 ảnh đủ dòng, THĂM DÒ; e9.json = bơm ứng viên cả pipeline, mô tả."""
import json, sys, tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np
import phan_tich_arm as p

BO = 6460                                              # ảnh thiếu dòng ở cả hai lần chạy e10c_4


def bo_anh(run, d):                                    # bản raw không có ảnh BO, để attack() chạy trên đúng 19 ảnh
    src = next(Path(run).glob('raw*.jsonl'))
    out = Path(d) / src.name
    out.write_text(''.join(l for l in src.open(encoding='utf-8') if json.loads(l).get('image_id') != BO), encoding='utf-8')
    return out


def p6(mot, bon):
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        x, y = p.attack(bo_anh(mot, a), 19), p.attack(bo_anh(bon, b), 19)
    return dict(n_images=19, attack_1core=x, attack_4core=y, larger_with_4_cores=sum(y[k]['ratio'] > x[k]['ratio'] for k in x), of=6)


def e9(run):                                           # thời gian thêm so với N=0 theo ảnh, trung vị các lần lặp, trung bình 20 ảnh
    d = defaultdict(list)
    for r in p.rows(run, 'cell'):
        d[r['backend'], r['geometry'], r['cap'], r['n'], r['image_id']].append(r['total_ns'] / 1e6)
    m, out = {k: float(np.median(v)) for k, v in d.items()}, {}
    for be, g, cap, n in sorted({k[:4] for k in m}, key=str):
        ids = [k[4] for k in m if k[:4] == (be, g, cap, n)]
        base = [next((m[q] for q in m if q[0] == be and q[3] == 0 and q[4] == i), None) for i in ids]
        x = np.array([m[be, g, cap, n, i] for i in ids])
        out[f'{be}|{g}|{cap}|{n}'] = dict(n_images=len(ids), ms=float(x.mean()), ratio_to_n0=None if None in base else float(np.exp(np.mean(np.log(x / np.array(base))))))
    return out


if __name__ == '__main__':
    S, R, O = (Path(x) for x in sys.argv[1:4])
    O.mkdir(parents=True, exist_ok=True)
    A, B, mc, E = S / 'a36-full-03', S / 'a36-full-02', R / 'amd_multicore_20261204/full-01', R / 'amd_20261124/full-01'
    ghi = lambda n, x: (O / n).write_text(json.dumps(x, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    ry = p.findings(E / 'e1/run', E / 'e1nc1l/run', mc / 'cores1/aa320/run', mc / 'cores1/e10cmc/run', mc / 'cores4/e10cmc/run')
    for ten, X in (('chinh.json', A), ('do_nhay.json', B)):
        a = p.findings(X / 'e1/run', X / 'e1nc1l/run', X / 'aa320/run', X / 'e10c/run', None)
        a['attack_4core'], a['P6'] = {}, 'không đánh giá được: e10c_4 dở dang (DEVIATIONS mục 8)'
        ghi(ten, dict(ryzen=ry, a36=a, grid=p.grid_agreement(X / 'e1/run', E / 'e1/run')))
        print('==', ten, X.name)
        for k in ('P1', 'P2', 'P3', 'P4', 'P5', 'P6'):
            print(k, 'Ryzen', ry[k], '| A36', a[k])
        print({k: (round(v['ratio'], 4), round(v['mde_pct'], 2)) for k, v in a['aa'].items()})
    t = dict(full03=p6(A / 'e10c/run', A / 'e10c_4/run'), full02=p6(B / 'e10c/run', B / 'e10c_4/run'))
    ghi('p6_tham_do.json', t)
    print('P6 thăm dò', {k: (v['larger_with_4_cores'], v['of']) for k, v in t.items()})
    ghi('e9.json', dict(a36_1core=e9(A / 'e9mc_1/run'), a36_4core=e9(B / 'e9mc_4/run'), ryzen_1core=e9(mc / 'cores1/e9mc/run'), ryzen_4core=e9(mc / 'cores4/e9mc/run')))
