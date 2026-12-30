"""Tính lại độc lập M2-M5 của PREREG_CO_CHE_20261230 trên ext-01, chỉ thư viện chuẩn, không gọi hàm nào của du_bao.py; hệ số lấy từ du_bao_ryzen.json đã commit trước.
    python kiem_du_bao.py <du_bao_ryzen.json> <kl_v5s.json> <co_che.json> <tên>=<raw.jsonl> [...]"""
import json, math, sys
from collections import defaultdict
from statistics import median
H, KL, J = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:4])
T, bad, n = 100 / 3, 0, 0


def gia(be, w, real):
    c, l2 = H['mo_hinh'][be]['he_so'], math.log2(w['N'] + 1)
    if be == 'torch_pure':
        return c[0] + c[1] * w['K'] + c[2] * w['S'] + c[3] * w['N']
    return c[0] + c[1] * w['S'] * (1 + (6.54 / 3.04 if real else 0)) + c[2] * (w['V'] - w['S']) + c[3] * w['O'] + c[4] * w['N'] * l2


def so(ten, a, b):
    global bad, n
    n += 1
    if abs(a - b) > 1e-6 * max(1, abs(b)):
        bad += 1
        print('LỆCH', ten, a, b)


for s in sys.argv[4:]:
    ten, p = s.split('=')
    cell = defaultdict(list)
    for r in map(json.loads, open(p, encoding='utf-8')):
        if r['kind'] == 'frame' and r['backend'] in ('torch_pure', 'tv_nms'):
            cell[r['backend'], r['cap'], 'clean' if r['arm'].startswith('clean') else r['arm'], r['image_id']].append((r['total_ns'] / 1e6, r['nms_ns'] / 1e6))
    ids = sorted({k[3] for k in cell})
    for be in ('torch_pure', 'tv_nms'):
        for cap in (None, 300):
            w = {i: gia(be, KL['overload_img'][str(i)][f'{cap}|gop'], True) for i in ids}
            pr = {i: [a - b + w[i] > T for a, b in cell[be, cap, 'clean', i]] for i in ids}
            ms = {i: [a > T for a, _ in cell[be, cap, 'overload_img', i]] for i in ids}
            f = lambda d: sum(map(sum, d.values())) / sum(map(len, d.values()))
            err = median(abs(w[i] / median(b for _, b in cell[be, cap, 'overload_img', i]) - 1) for i in ids)
            hit = sum((sum(pr[i]) / len(pr[i]) > .5) == (sum(ms[i]) / len(ms[i]) > .5) for i in ids)
            o = J['phien'][ten][f'{be}|{cap}|overload_img']
            for a, b, c in (('dự báo', f(pr), 'dmr_du_bao'), ('đo', f(ms), 'dmr_do'), ('sai số', err, 'sai_so_tung_anh_trung_vi'), ('ảnh đúng', hit, 'anh_dung')):
                so(f'{ten} {be} {cap} {a}', b, o[c])
            print(f'{ten} {be:10s} {str(cap):4s} dự báo {100 * f(pr):.1f}% đo {100 * f(ms):.1f}% sai số NMS từng ảnh {100 * err:.1f}% đúng {hit}/{len(ids)}')
print(f'{n} số, lệch {bad}')
sys.exit(bad > 0)
