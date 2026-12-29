"""POST HOC: kiểm giả thuyết 'lời gọi trước có đoạn nối tiếp >= 3 ms' trên dữ liệu 04/12 (không dùng để đặt ra giả thuyết)."""
import json, statistics as st
from collections import defaultdict, Counter
A='/mnt/c/Data/rt_ryzen_backup_20261229/repo/sponge-sim/results/amd_multicore_20261204/full-01/'
for c in (1,2,4,5):
    for e,kind,nk in (('e9mc','cell','nms_ns'),('e10cmc','pipeline','nms_in_ns')):
        R=[json.loads(l) for l in open(A+f'cores{c}/{e}/run/raw_P1_cpu2.jsonl')]; g=defaultdict(list)
        for r in R:
            if r['kind']==kind: g[(r['backend'],r.get('image_id'))].append(r['total_ns']-r[nk])
        m={k:st.median(v) for k,v in g.items()}; N=Counter();S=Counter();T=[]
        for p,r in zip(R,R[1:]):
            if r['kind']!=kind or p['kind']!=kind: continue
            k='>=3ms' if p[nk]>=3e6 else '<3ms'; h=r['total_ns']-r[nk]>m[r['backend'],r.get('image_id')]+5e6; N[k]+=1; S[k]+=h
            if h: T.append((r['backend'],p['backend'],round(p[nk]/1e6,1),round(r['total_ns']/1e6)))
        print(f'{c} lõi {e}:',{k:f"{S[k]}/{N[k]}" for k in N},T[:8])
