"""Tính lại độc lập từ raw, chỉ thư viện chuẩn, không dùng chung hàm với phan_tich_*.py. So với các json đã xuất; lệch quá dung sai thì thoát mã 1.
    python kiem_doc_lap.py arm   <phiên A36> <json>
    python kiem_doc_lap.py alloc <thư mục chứa al_*> <json>
    python kiem_doc_lap.py paced <json> <run-dir> ...
    python kiem_doc_lap.py seq   <run-dir> <json của rt_deadline/analyze.py>"""
import glob, json, math, sys
from statistics import mean, median
bad = n = 0


def so(ten, a, b, tol=1e-6):
    global bad, n
    n += 1
    if abs(a - b) > tol * max(1, abs(a), abs(b)):
        bad += 1
        print('LỆCH', ten, a, b)


def doc(p, *kinds):
    for line in open(p, encoding='utf-8'):
        r = json.loads(line)
        if r['kind'] in kinds:
            yield r


def raw(d):
    return sorted(glob.glob(d + '/raw*.jsonl'))[0]


def arm(root, js):
    J = json.load(open(js, encoding='utf-8'))['a36']

    def med(p, **eq):
        return median(r['nms_ns'] for r in doc(p, 'micro') if all(r[k] == v for k, v in eq.items())) / 1e6
    e1, c1, R = raw(root + '/e1/run'), raw(root + '/e1nc1l/run'), []
    for k, v in J['dose_1e4_over_1e2'].items():
        b, g = k.split('|')
        q = dict(anchors=10000, backend=b, geometry=g)
        top, low = med(e1, nc=80, cap=None, n=10000, **q), med(e1, nc=80, cap=None, n=100, **q)
        R.append(top / low)
        so('P1 ' + k, top / low, v['ratio'])
        so('P3 ' + k, top / med(e1, nc=80, cap=300, n=10000, **q), J['uncapped_over_top300'][k]['ratio'])
        so('P4 ' + k, med(c1, nc=1, cap=None, n=10000, **q) / med(c1, nc=80, cap=None, n=10000, **q), J['one_class_over_80'][k]['ratio'])
    so('P2', max(R) / min(R), J['P2']['spread'])
    for step, key in (('e10c', 'attack_1core'), ('e10c_4', 'attack_4core')):
        cells = {}
        for r in doc(raw(f'{root}/{step}/run'), 'pipeline'):
            a = 'clean' if r['arm'].startswith('clean') else r['arm']
            cells.setdefault((r['backend'], a, r['image_id'], r['arm'], r['seed']), []).append((r['total_ns'], r['nms_in_ns']))
        M = {k: (median(x[0] for x in v), median(x[1] for x in v)) for k, v in cells.items()}
        for k, v in J[key].items():
            me, be = k.split('|')
            C = {}
            for (b, a, i, _, _), t in M.items():
                if b == be and a == 'clean':
                    C.setdefault(i, []).append(t)
            C = {i: (mean(x[0] for x in t), mean(x[1] for x in t)) for i, t in C.items()}
            A = [(i, t) for (b, a, i, _, _), t in M.items() if b == be and a == me]
            so(f'{step} {k} tỷ số', math.exp(mean(math.log(t[0] / C[i][0]) for i, t in A)), v['ratio'])
            d, dn = mean(t[0] - C[i][0] for i, t in A), mean(t[1] - C[i][1] for i, t in A)
            so(f'{step} {k} ms', d / 1e6, v['added_ms'])
            so(f'{step} {k} phần NMS', dn / d, v['nms_share_of_added'])


def alloc(root, js):
    J, X, Y = json.load(open(js, encoding='utf-8')), [], []
    for name, v in J['processes'].items():
        c, a = [], []
        for r in doc(raw(f'{root}/{name}/run'), 'pipeline'):
            if r['backend'] == 'tv_nms':
                (a if r['method'] else c).append((r['minflt'] / 1000, r['total_ns'] / 1e6))
        so(name + ' sạch', mean(y for _, y in c), v['clean_mean_ms'])
        so(name + ' tấn công', mean(y for _, y in a), v['attack_mean_ms'])
        so(name + ' lệch fault', 1000 * (mean(x for x, _ in a) - mean(x for x, _ in c)), v['mean_fault_difference_attack_minus_clean'])
        if name.startswith('al_D'):
            X += [x for x, _ in c]
            Y += [y for _, y in c]
    f = J['law_clean_default']
    if f:
        mx, my = mean(X), mean(Y)
        sxy, sxx, syy = sum((x - mx) * (y - my) for x, y in zip(X, Y)), sum((x - mx) ** 2 for x in X), sum((y - my) ** 2 for y in Y)
        so('hệ số', sxy / sxx, f['ms_per_1000_faults'])
        so('r', sxy / math.sqrt(sxx * syy), f['r'])


def paced(js, *dirs):
    J, dem = json.load(open(js, encoding='utf-8')), {}
    for d in dirs:
        ok = {}
        for r in doc(d + '/raw.jsonl', 'paced', 'stream_end'):
            k = (r['round'], r['backend'], r['cap'], r['arm'])
            if r['kind'] == 'paced':
                ok[k] = ok.get(k, 0) + (r['end_ns'] <= r['arrival_ns'] + r['period_ns'])
            else:
                dem.setdefault('|'.join(map(str, k[1:])), []).append(100 * (1 - ok.get(k, 0) / r['arrived']))
    for k, v in J.items():
        so(k, mean(dem[k]), v['bad_pct'])


def seq(d, js):
    J, m = json.load(open(js, encoding='utf-8')), {}
    for r in doc(d + '/raw.jsonl', 'frame'):
        a = 'clean' if r['arm'] in ('clean_a', 'clean_b') else r['method'] or r['arm']
        m.setdefault((f"{r['backend']}|{r['cap']}", a), []).append(r['total_ns'] / 1e6)
    for k, c in J['cells'].items():
        for a, v in dict(c['arms'], clean=c['clean']).items():
            x = sorted(m[k, a])
            so(f'{k} {a} trễ', sum(t > J['deadline_ms'] for t in x) / len(x), v['dmr'])
            h = .99 * (len(x) - 1)
            so(f'{k} {a} p99', x[int(h)] + (h - int(h)) * (x[min(int(h) + 1, len(x) - 1)] - x[int(h)]), v['p99_ms'])


globals()[sys.argv[1]](*sys.argv[2:])
print(f'{sys.argv[1]}: {n} số, lệch {bad}')
sys.exit(bad > 0 or n == 0)
