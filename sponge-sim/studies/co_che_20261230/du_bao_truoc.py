"""Dự báo bằng SỐ, ghi trước khi mở dữ liệu của ext-01: phần ngoài NMS lấy từ khung sạch của phiên HIỆU CHUẨN (30 ảnh khác), NMS suy từ khối lượng từng ảnh.
Kèm luật chọn cap: C lớn nhất mà trường hợp XẤU NHẤT (C hộp rời nhau, tất cả sống sót) cộng p99 phần ngoài NMS vẫn trong hạn.
    python du_bao_truoc.py <raw e1> <raw e1nc1l> <kl_e1> <kl_nc1> <json ra> <tên>=<raw hiệu chuẩn>=<kl ảnh>=<hạn ms> [...]"""
import json, sys
import numpy as np
import du_bao as D
H, out = D.khop(sys.argv[1:3], sys.argv[3:5]), {}
for spec in sys.argv[6:]:
    ten, raw, kl, han = spec.split('=')
    F, KL, han = D.khung(raw, True), json.load(open(kl)), float(han)
    for be in D.BE:
        x = np.array(H[be]['he_so'])
        rest = np.concatenate([v[:, 0] - v[:, 1] for k, v in F.items() if k[0] == be])
        o = dict(ngoai_nms_p50=float(np.median(rest)), ngoai_nms_p99=float(np.quantile(rest, .99)))
        for cap in ('None', '300'):
            for arm in ('overload_img', 'inject_max'):
                W = [KL['inject_max']] if arm == 'inject_max' else list(KL[arm].values())
                for that in ((True, False) if be == 'tv_nms' and arm == 'overload_img' else (True,)):
                    n = np.array([D.nms_ms(be, w[f'{cap}|gop'], x, that and arm != 'inject_max') for w in W])
                    t = rest[None, :] + n[:, None]
                    o[f'{cap}|{arm}' + ('' if that else '|khong_hieu_chinh')] = dict(nms_p50_ms=float(np.median(n)), dmr=float((t > han).mean()), p99_ms=float(np.quantile(t, .99)))
        f = lambda c: D.nms_ms(be, dict(N=c, K=c, S=c * (c - 1) / 2, V=c * (c - 1) / 2, O=0), x, True)
        o['C_an_toan'] = max((c for c in range(1, 8401) if o['ngoai_nms_p99'] + f(c) <= han), default=0)
        out[f'{ten}|{be}'] = o
json.dump(dict(mo_hinh=H, du_bao=out), open(sys.argv[5], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(k, {a: ({c: round(d, 3) for c, d in b.items()} if isinstance(b, dict) else round(b, 2)) for a, b in v.items()})
