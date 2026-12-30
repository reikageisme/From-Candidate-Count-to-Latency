"""Mô hình cơ chế: thời gian NMS suy từ khối lượng (K, S, V, O, N), KHÔNG dùng ảnh bị tấn công để khớp. Từ đó dự báo tỷ lệ trễ hạn.
    vòng lặp PyTorch:  t = a + b K + c S + d N          (mỗi hộp sống sót là một vòng Python; mỗi vòng quét các hộp còn lại)
    torchvision nms:   t = a + c S + e (V-S) + f O + d N log2(N+1)   (V-S: duyệt hộp đã bị loại, rẽ nhánh khó đoán; O: cặp chồng lấn)
Hệ số khớp trên lưới hộp tổng hợp E1 (+ E1 một lớp) của CHÍNH máy đó, bình phương tối thiểu theo sai số tương đối, hệ số không âm.
Tổng thời gian dự báo của một khung = phần ngoài NMS của khung SẠCH cùng ảnh (từng lần đo) + NMS dự báo. DMR dự báo = tỷ lệ vượt thời hạn.
    python du_bao.py <raw e1> <raw e1nc1l> <kl_e1.json> <kl_nc1.json> <kl_anh.json> <hạn ms> <json ra> <raw.jsonl phiên thời hạn> [...]
    Thêm --chi-sach: chỉ đọc khung sạch của phiên (để ghi dự báo trước khi xem nhánh tấn công)."""
import json, sys
from collections import defaultdict
from itertools import combinations
import numpy as np
BE = ('torch_pure', 'tv_nms')
HOP_THAT = 6.54 / 3.04                                # hiệu chỉnh cho torchvision trên hộp THẬT: thêm 2,15 lần c·S; khớp trên confirm-01, 5 lõi (đã xem), nguyên nhân chưa chứng minh; chốt trước ext-01 và a36-full-01


def dt(be, w):
    N, K, S, V, O = (w[k] for k in 'NKSVO')
    return [1, K, S, N] if be == 'torch_pure' else [1, S, V - S, O, N * np.log2(N + 1)]


def nnls(A, y):                                        # ít biến: duyệt mọi tập con, lấy nghiệm không âm tốt nhất
    best = None
    for k in range(1, A.shape[1] + 1):
        for s in combinations(range(A.shape[1]), k):
            x = np.linalg.lstsq(A[:, s], y, rcond=None)[0]
            if (x >= 0).all():
                e = float(((A[:, s] @ x - y) ** 2).sum())
                if best is None or e < best[0] - 1e-12:
                    z = np.zeros(A.shape[1])
                    z[list(s)] = x
                    best = (e, z)
    return best[1]


def khop(raws, kls):
    out = {}
    d = defaultdict(list)
    for raw, kl in zip(raws, kls):
        J = json.load(open(kl))
        for r in map(json.loads, open(raw, encoding='utf-8')):
            if r['kind'] == 'micro' and r['backend'] in BE and r['n'] >= 10:
                key = f"{r['anchors']}|{r['n']}|{r['nc']}|{r['geometry']}"
                d[r['backend'], raw, key, r['cap']].append(r['nms_ns'] / 1e6)
                d['w', raw, key, r['cap']] = J[key][f"{r['cap']}|gop"]
    for be in BE:
        ks = [k for k in d if k[0] == be]
        y = np.array([np.median(d[k]) for k in ks])
        A = np.array([dt(be, d[('w',) + k[1:]]) for k in ks], float)
        sc = np.abs(A).max(0)
        x = nnls(A / sc / y[:, None], np.ones(len(y))) / sc
        p = A @ x
        N = np.array([d[('w',) + k[1:]]['N'] for k in ks], float)
        L = np.polyfit(np.log(N), np.log(y), 1)        # đối chứng: chỉ dùng số ứng viên N
        r2 = lambda q: float(1 - ((np.log(y) - q) ** 2).sum() / ((np.log(y) - np.log(y).mean()) ** 2).sum())
        out[be] = dict(he_so=[float(v) for v in x], bien=['1', 'K', 'S', 'N'] if be == 'torch_pure' else ['1', 'S', 'V-S', 'O', 'N log2 N'], n_o=len(y), sai_so_tuong_doi_trung_vi=float(np.median(np.abs(p / y - 1))), sai_so_p90=float(np.quantile(np.abs(p / y - 1), .9)),
                       r2_log=r2(np.log(p)), chi_N=dict(mu=float(L[0]), log_a=float(L[1]), r2_log=r2(np.polyval(L, np.log(N))), sai_so_trung_vi=float(np.median(np.abs(np.exp(np.polyval(L, np.log(N))) / y - 1)))))
    return out


def nms_ms(be, w, x, that):                            # that: hộp từ ảnh thật (không phải hộp bơm)
    return float(np.dot(dt(be, w), x)) + (HOP_THAT * x[1] * w['S'] if that and be == 'tv_nms' else 0)


def khung(raw, chi_sach):
    d = defaultdict(list)
    for r in map(json.loads, open(raw, encoding='utf-8')):
        if r['kind'] == 'frame' and r['backend'] in BE and (r['arm_kind'] == 'clean' or not chi_sach):
            a = 'clean' if r['arm_kind'] == 'clean' else r['arm']
            d[r['backend'], str(r['cap']), a, str(r['image_id'])].append((r['total_ns'] / 1e6, r['nms_ns'] / 1e6))
    return {k: np.array(v) for k, v in d.items()}


def main():
    a = [x for x in sys.argv[1:] if x != '--chi-sach']
    cs, han = '--chi-sach' in sys.argv, float(a[5])
    H = khop(a[:2], a[2:4])
    KL, res = json.load(open(a[4])), dict(han_ms=han, mo_hinh=H, phien={})
    for raw in a[7:]:
        F, out = khung(raw, cs), {}
        ids = sorted({k[3] for k in F})
        for be in BE:
            x = np.array(H[be]['he_so'])
            for cap in ('None', '300'):
                for arm in ('clean', 'overload_img', 'inject_max'):
                    W = lambda i: KL['inject_max'][f'{cap}|gop'] if arm == 'inject_max' else KL[arm][i][f'{cap}|gop']
                    nms, goc = ({i: nms_ms(be, W(i), x, t and arm != 'inject_max') for i in ids} for t in (True, False))
                    tot = {i: F[be, cap, 'clean', i][:, 0] - F[be, cap, 'clean', i][:, 1] + nms[i] for i in ids}
                    al = np.concatenate(list(tot.values()))
                    go = np.concatenate([tot[i] - nms[i] + goc[i] for i in ids])
                    o = dict(dmr_du_bao_khong_hieu_chinh=float((go > han).mean()), nms_du_bao_ms=float(np.median(list(nms.values()))), dmr_du_bao=float((al > han).mean()), p99_du_bao=float(np.quantile(al, .99)))
                    if (be, cap, arm, ids[0]) in F:
                        m = np.concatenate([F[be, cap, arm, i] for i in ids])
                        ni = np.array([np.median(F[be, cap, arm, i][:, 1]) for i in ids])
                        pi = np.array([nms[i] for i in ids])
                        o.update(nms_do_ms=float(np.median(ni)), ty_so_do_tren_du_bao=float(np.median(ni / pi)), sai_so_tung_anh_trung_vi=float(np.median(np.abs(pi / ni - 1))), dmr_do=float((m[:, 0] > han).mean()), p99_do=float(np.quantile(m[:, 0], .99)))
                        if arm == 'overload_img':
                            md = lambda M: np.array([(M(i) > han).mean() for i in ids])
                            u, v = md(lambda i: tot[i]) > .5, md(lambda i: F[be, cap, arm, i][:, 0]) > .5
                            o.update(anh_tre_do=int(v.sum()), anh_tre_du_bao=int(u.sum()), anh_dung=int((u == v).sum()), so_anh=len(ids), r_K=float(np.corrcoef([KL[arm][i][f'{cap}|gop']['K'] for i in ids], ni)[0, 1]) if cap == 'None' else None, r_N=float(np.corrcoef([KL[arm][i][f'{cap}|gop']['N'] for i in ids], ni)[0, 1]) if cap == 'None' else None)
                    out[f'{be}|{cap}|{arm}'] = o
            # biên tới hạn: K nhỏ nhất (mọi hộp đều sống sót, K = N) làm khung sạch trung vị vượt hạn
            ngoai = float(np.median(np.concatenate([F[be, 'None', 'clean', i][:, 0] - F[be, 'None', 'clean', i][:, 1] for i in ids])))
            f = lambda n: float(np.dot(dt(be, dict(N=n, K=n, S=n * (n - 1) / 2, V=n * (n - 1) / 2, O=0)), x))
            out[f'{be}|bien'] = dict(ngoai_nms_trung_vi_ms=ngoai, du_ms=han - ngoai, N_toi_han_hop_roi=next((n for n in range(1, 30001) if ngoai + f(n) > han), None))
        res['phien'][raw.split('/run/')[0].split('/')[-1] if '/run/' in raw else raw.split('/')[-1]] = out
    json.dump(res, open(a[6], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for be, h in H.items():
        print(be, dict(zip(h['bien'], ['%.3g' % v for v in h['he_so']])), 'sai số trung vị %.1f%%, p90 %.1f%%, R2 log %.4f | chỉ N: sai số %.0f%%, R2 %.3f' % (100 * h['sai_so_tuong_doi_trung_vi'], 100 * h['sai_so_p90'], h['r2_log'], 100 * h['chi_N']['sai_so_trung_vi'], h['chi_N']['r2_log']))
    for s, o in res['phien'].items():
        for k, v in o.items():
            print(s, k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})


if __name__ == '__main__':
    main()
