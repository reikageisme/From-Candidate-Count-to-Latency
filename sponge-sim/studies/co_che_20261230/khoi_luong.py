"""Khối lượng công việc THẬT của NMS tham lam, đếm bằng thuật toán, không bấm giờ.
    N = số ứng viên vào NMS; K = số hộp sống sót (số vòng lặp ngoài, TRƯỚC khi cắt 300); S = tổng số hộp còn sống phải so IoU; V = tổng số vị trí phải duyệt (vòng trong của torchvision duyệt cả hộp đã bị loại); O = số cặp thật sự chồng lấn (giao > 0).
    python khoi_luong.py e1 <raw E1> <json ra>
    python khoi_luong.py anh <v8n|v5s320> <thư mục nhiễu loạn> <index.json> <json ra>"""
import json, sys, zlib
from pathlib import Path
import numpy as np
import torch
SIM = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(SIM / 'src'), str(SIM / 'studies/rt_deadline'), str(SIM / 'studies/ext_20261230')]
torch.set_num_threads(2)


def dem(box, sc, cl=None, iou=.45):
    """Đếm N, K, S, V, O. cl khác None: từng lớp riêng (class-aware) rồi cộng."""
    if cl is not None:
        r = [dem(box[cl == c], sc[cl == c], None, iou) for c in np.unique(cl)]
        return dict(N=len(sc), K=sum(x['K'] for x in r), S=sum(x['S'] for x in r), V=sum(x['V'] for x in r), O=sum(x['O'] for x in r), lop=len(r))
    o = np.argsort(-sc, kind='stable')
    b = box[o].astype(np.float32)
    a = np.clip(b[:, 2] - b[:, 0], 0, None) * np.clip(b[:, 3] - b[:, 1], 0, None)
    song, K, S, V, O, n = np.arange(len(b)), 0, 0, 0, 0, len(b)
    while len(song):
        i, r = song[0], song[1:]
        K, S, V = K + 1, S + len(r), V + n - 1 - int(i)
        w = np.clip(np.minimum(b[r, 2], b[i, 2]) - np.maximum(b[r, 0], b[i, 0]), 0, None) * np.clip(np.minimum(b[r, 3], b[i, 3]) - np.maximum(b[r, 1], b[i, 1]), 0, None)
        O += int((w > 0).sum())
        song = r[w / (a[i] + a[r] - w + 1e-6) <= iou]
    return dict(N=n, K=K, S=S, V=V, O=O)


def ca_hai(act):                                       # act [N, 6]; không cap và top-300, gộp lớp và từng lớp
    act = act.numpy() if hasattr(act, 'numpy') else act
    top = act[np.argsort(-act[:, 4], kind='stable')[:300]]
    return {f'{c}|{k}': dem(x[:, :4], x[:, 4], x[:, 5] if k == 'lop' else None) for c, x in (('None', act), ('300', top)) for k in ('gop', 'lop')}


def e1(raw, out):
    from sponge_sim import inject
    tau = .01
    seen = {}
    for r in map(json.loads, open(raw, encoding='utf-8')):
        if r['kind'] == 'micro':
            seen.setdefault((r['anchors'], r['n'], r['nc'], r['geometry']), (r['inject_seed'], r['inject_sha256']))
    res = {}
    for (A, n, nc, g), (seed, sha) in seen.items():
        for t in (tau, .25):
            d, meta = inject.make(n, g, seed, anchors=A, tau=t, nc=nc)
            if meta['sha256'] == sha:
                break
        else:
            raise SystemExit(f'không dựng lại được hộp {A, n, nc, g}')
        res[f'{A}|{n}|{nc}|{g}'] = ca_hai(d[d[:, 4] > t])
    Path(out).write_text(json.dumps(res, indent=0) + '\n', encoding='utf-8')
    print(len(res), 'ô, SHA hộp khớp raw')


def anh(model, atk, index, out):
    import stream_ext as sx
    from sponge_sim import inject
    from sponge_sim.cohorts import REPO
    class W:
        def write(self, r): pass
    M, _ = sx.load_model(dict(model=model), W(), 2)
    idx = json.loads(Path(index).read_text(encoding='utf-8'))
    ids = json.loads((SIM / 'studies/rt_confirm/images_confirm.json').read_text(encoding='utf-8'))['ids']
    data = REPO / 'outputs/datasets/coco_val2017_extended'
    names = {im['id']: im['file_name'] for im in json.loads((data / 'instances_subset.json').read_text(encoding='utf-8'))['images']}
    head, res = sx.HEAD[model], dict(clean={}, overload_img={})
    d, _ = inject.make(head, 'disjoint', 1100 + zlib.crc32(f'{head}|{head}|80|disjoint'.encode()) % 100000, anchors=head, tau=.25, nc=80)
    res['inject_max'] = ca_hai(d[d[:, 4] > .25])
    for i in ids:
        p = Path(atk) / f'overload_img_{i}.npy'
        if sx.rt.sha256(p) != idx['items'][str(i)]['sha256']:
            raise SystemExit('SHA nhiễu loạn lệch')
        _, clean = M['open'](data / 'images' / names[i])
        for arm, x in (('clean', clean), ('overload_img', (clean + torch.from_numpy(np.load(p))[None]).clamp(0, 1))):
            with torch.no_grad():
                q = M['decode'](M['predict'](x))
            res[arm][str(i)] = ca_hai(q[q[:, 4] > .25])
    Path(out).write_text(json.dumps(res, indent=0) + '\n', encoding='utf-8')
    for arm in ('clean', 'overload_img'):
        v = [x['None|gop'] for x in res[arm].values()]
        print(model, arm, {k: float(np.median([a[k] for a in v])) for k in 'NKSVO'})
    print(model, 'inject_max', res['inject_max']['None|gop'])


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
