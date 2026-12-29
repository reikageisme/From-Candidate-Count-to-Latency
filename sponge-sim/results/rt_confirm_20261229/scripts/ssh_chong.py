"""THĂM DÒ (sai lệch 1): đoạn đầu lượt cores5/1_yen chồng với kết nối SSH của lệnh khởi động phiên. Bỏ mọi ảnh có khung trong đoạn đó, tính lại DMR của ô 5 lõi YÊN. argv: thư mục phiên"""
import json,sys
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
R=Path(sys.argv[1]); END=datetime(2026,12,29,18,21,53,tzinfo=timezone.utc).timestamp(); F=[]
for d in('1_yen','4_yen'):
    F+=[dict(r,run=d) for r in map(json.loads,open(R/'cores5'/d/'run/raw.jsonl',encoding='utf-8')) if r['kind']=='frame']
A=[r for r in F if r['run']=='1_yen']; print('khung đo đầu tiên',datetime.fromtimestamp(A[0]['wall_utc'],timezone.utc).time(),'| SSH đóng khoảng 18:21:50, lấy mốc 18:21:53')
E=[r for r in A if r['wall_utc']<END]; bad={r['image_id'] for r in E}; print('khung trong đoạn chồng',len(E),'/',len(A),'| ảnh',len(bad),'| khung chậm hơn hạn không phải vòng lặp',sum(r['total_ns']>1e9/30 and r['backend']!='torch_pure' for r in E))
def dmr(skip):
    m=defaultdict(lambda:defaultdict(list))
    for r in F:
        if r['image_id'] not in skip: m[r['backend'],str(r['cap']),'clean' if r['arm_kind']=='clean' else r['arm']][r['image_id']].append(r['total_ns']>1e9/30)
    return {k:100*sum(sum(v)/len(v) for v in d.values())/len(d) for k,d in m.items()}
a,b=dmr(set()),dmr(bad)
for k in sorted(a): 
    if a[k] or b[k]: print(k,f'{a[k]:.2f}% -> {b[k]:.2f}%')
