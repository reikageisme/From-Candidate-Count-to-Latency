"""Kiểm phụ của phiên cap-01 (mục 4 của DEVIATIONS_EXT_RYZEN_20261230.md). Chỉ thư viện chuẩn, không dùng chung hàm với phan_tich_cap.py.
    python kiem_cap.py <thư mục phiên đã giải nén>"""
import json, sys
from collections import defaultdict
from datetime import datetime, timezone
from statistics import median
S, HAN = sys.argv[1].rstrip('/'), 1000 / 30
rd = lambda p: [json.loads(l) for l in open(f'{S}/{p}/run/raw.jsonl', encoding='utf-8')]
D = {f'{g}_{i}': rd(f'{g}_{i}') for g in ('cap5', 'cap4', 'capv5') for i in (1, 2)}
F = {p: [r for r in v if r['kind'] == 'frame'] for p, v in D.items()}
ms = lambda r: r['total_ns'] / 1e6
print('trường của một khung:', sorted(F['cap5_1'][0]))
for p, v in D.items():
    q = [r for r in v if r['kind'] == 'reference']
    print(p, 'khung', len(F[p]), 'điểm tham chiếu', len(q), 'cờ', sum(r['flagged'] for r in q), 'trôi tối đa %.2f%%' % (100 * max(abs(r['rel_change']) for r in q)))


def dmr(p, b, c, arm):
    x = [ms(r) for r in F[p] if (r['backend'], r['cap'], r['arm']) == (b, c, arm)]
    return sum(t > HAN for t in x) / len(x)


print('\nC50 từng lượt')
for g, caps in (('cap5', (150, 166, 176, 190)), ('cap4', (130, 142, 156, 168))):
    for i in (1, 2):
        y = [dmr(f'{g}_{i}', 'torch_pure', c, 'inject_max') for c in caps]
        c50 = next((a + (.5 - s) / (t - s) * (b - a) for a, b, s, t in zip(caps, caps[1:], y, y[1:]) if s < .5 <= t), None)
        print(f'{g}_{i}', [f'{100 * v:.2f}%' for v in y], 'C50', c50)

utc = lambda h, m, s: datetime(2026, 12, 30, h, m, s, tzinfo=timezone.utc).timestamp()
W = [r for r in F['cap5_1'] if utc(10, 8, 7) <= r['wall_utc'] <= utc(10, 10, 24)]
cell = defaultdict(list)
for r in F['cap5_1']:
    cell[r['backend'], r['cap'], r['arm'], r['image_id']].append(ms(r))
d = [ms(r) - median(cell[r['backend'], r['cap'], r['arm'], r['image_id']]) for r in W]
print('\nkhung trong cửa sổ SSH', len(W), 'trên', len(F['cap5_1']))
if W:
    print('lệch so với trung vị cùng ô, cùng ảnh: %.2f đến %+.2f ms, trung vị %+.3f; trễ %d' % (min(d), max(d), median(d), sum(ms(r) > HAN for r in W)))

print('\nkhung trễ lẻ ở các mức cap mà dự báo là khoảng 0%')
for p, v in F.items():
    for r in v:
        if ms(r) > HAN and not (r['arm'] == 'inject_max' and (r['backend'], r['cap']) in (('torch_pure', 166), ('torch_pure', 176), ('torch_pure', 190), ('torch_pure', 156), ('torch_pure', 168), ('tv_nms', 2000))):
            k = [ms(x) for x in v if (x['backend'], x['cap'], x['arm'], x['image_id']) == (r['backend'], r['cap'], r['arm'], r['image_id'])]
            print(p, r['backend'], r['cap'], r['arm'], 'ảnh', r['image_id'], datetime.fromtimestamp(r['wall_utc'], timezone.utc).strftime('%H:%M:%S'), 'tổng %.1f nms %.1f; trung vị cùng ô %.1f' % (ms(r), r['nms_ns'] / 1e6, median(k)))

print('\ntrung vị NMS và phần ngoài NMS (ms), hộp bơm')
for p, v in F.items():
    for b, c in sorted({(r['backend'], r['cap']) for r in v}):
        x = [r for r in v if (r['backend'], r['cap'], r['arm']) == (b, c, 'inject_max')]
        print(p, b, c, 'nms %.2f' % median(r['nms_ns'] / 1e6 for r in x), 'ngoài %.2f' % median((r['total_ns'] - r['nms_ns']) / 1e6 for r in x))

print('\ngai ngoài NMS: phần ngoài NMS vượt trung vị cùng kernel, cap, nhánh quá 8 ms (thăm dò, tiêu chí đặt sau khi thấy số)')


def gai(frames):
    c = defaultdict(list)
    for r in frames:
        c[r['backend'], r['cap'], r['arm']].append((r['total_ns'] - r['nms_ns']) / 1e6)
    n = defaultdict(lambda: [0, 0])
    for (b, _, a), x in c.items():
        m, a = median(x), 'sạch' if a.startswith('clean') else a
        n[b, a][0] += sum(t - m > 8 for t in x)
        n[b, a][1] += len(x)
    return n


tong = defaultdict(lambda: [0, 0])
for p, v in F.items():
    for k, (a, b) in gai(v).items():
        tong[k][0] += a
        tong[k][1] += b
print('cap-01', {' '.join(k): f'{a}/{b}' for k, (a, b) in sorted(tong.items())})
if len(sys.argv) > 2:
    tong = defaultdict(lambda: [0, 0])
    for p in ('v5s_1', 'v5s_2'):
        for k, (a, b) in gai([r for r in map(json.loads, open(f'{sys.argv[2]}/{p}/run/raw.jsonl', encoding='utf-8')) if r['kind'] == 'frame']).items():
            tong[k][0] += a
            tong[k][1] += b
    print('ext-01 YOLOv5s', {' '.join(k): f'{a}/{b}' for k, (a, b) in sorted(tong.items())})

print('\nC4 và số hộp vào NMS')
for g, caps in (('cap5', (150, 166, 176, 190, 1626)), ('cap4', (130, 142, 156, 168, 1498)), ('capv5', (807, 2000))):
    u = {r['image_id']: r['n_by_tau']['0.25'] for r in F[g + '_1'] if r['arm'] == 'clean_a'}
    print(g, 'ảnh', len(u), 'ứng viên sạch nhiều nhất', max(u.values()), 'ảnh bị cắt', {c: sum(n > c for n in u.values()) for c in caps + (43,)},
          'hộp bơm vào NMS đúng bằng cap:', all(r['nms_input'] == r['cap'] for i in (1, 2) for r in F[f'{g}_{i}'] if r['arm'] == 'inject_max'))

print('\ntrễ trong cửa sổ SSH so với phần còn lại của cap5_1')
for k in sorted({(r['backend'], r['cap'], r['arm']) for r in W}):
    x = [ms(r) > HAN for r in W if (r['backend'], r['cap'], r['arm']) == k]
    y = [ms(r) > HAN for r in F['cap5_1'] if (r['backend'], r['cap'], r['arm']) == k and r not in W] if sum(x) else [0]
    if sum(x):
        print(k, f'{sum(x)}/{len(x)}', f'còn lại {sum(y)}/{len(y)}')
