"""THĂM DÒ, viết sau khi thấy số: khung chậm ngoài NMS theo độ dài NMS của khung liền trước (cùng đơn vị nên cùng ô), khung trễ, ảnh trễ theo số ứng viên."""
import json,statistics as st,sys
from collections import defaultdict
from pathlib import Path
B=Path(sys.argv[1]); R=B/'confirm-01'; out={}
S=defaultdict(lambda:[0,0,0]); nm=defaultdict(list); lib=defaultdict(lambda:[0,0]); r0=0; ref=[]; I=defaultdict(lambda:defaultdict(list)); N={}; where=defaultdict(int); stg=defaultdict(int)
for f in sorted(R.glob('cores*/*/run/raw.jsonl')):
    L=[json.loads(l) for l in open(f,encoding='utf-8')]; ref+=[abs(r['rel_change']) for r in L if 'rel_change' in r]; F=[r for r in L if r['kind']=='frame']; m=defaultdict(list); lv=f.parts[-4]; env=f.parts[-3][2:]
    for r in F: m[r['backend'],r['cap']].append(r['total_ns']-r['nms_ns'])
    m={k:st.median(v) for k,v in m.items()}; mp={k:st.median(r[k] for r in F) for k in('pre_ns','fwd_ns')}
    for r in F:
        c=(r['backend'],r['cap'],'clean' if r['arm_kind']=='clean' else r['arm']); slow=r['total_ns']-r['nms_ns']>m[c[:2]]+5e6; late=r['total_ns']>1e9/30
        s=S[c]; s[0]+=1; s[1]+=slow; s[2]+=late; nm[c].append(r['nms_ns']/1e6)
        if slow: where['pre' if r['pre_ns']-mp['pre_ns']>r['fwd_ns']-mp['fwd_ns'] else 'fwd']+=1
        if c[0]=='torch_pure' and c[2]=='overload_img' and c[1] is None: I[lv][r['image_id']].append(late); N[r['image_id']]=r['n_by_tau']
        if c[0]!='torch_pure' and late: r0+=r['rep']==0
print('tham chiếu lệch lớn nhất',max(ref) if ref else [k for k in L[1]]); print('rep 0 trong khung trễ thư viện',r0,'| công đoạn chậm nhất',dict(where))
g=defaultdict(lambda:[0,0])
for c,(n,s,l) in sorted(S.items(),key=str):
    med=st.median(nm[c]); b='>=3 ms' if med>=3 else '<3 ms'; g[b][0]+=n; g[b][1]+=s; print(c,'khung',n,'chậm',s,'trễ',l,'NMS trung vị',round(med,2))
print('khung chậm ngoài NMS theo NMS trung vị của ô',dict(g))
for lv,d in I.items():
    p={i:sum(v)/len(v) for i,v in d.items()}; k=[i for i in p if p[i]>0]; t=lambda i:max(N[i].values()) if isinstance(N[i],dict) else N[i]
    key=lambda i:N[i].get('0.25',N[i].get(0.25)) if isinstance(N[i],dict) else N[i]
    print(lv,'ảnh trễ >=1 lần',len(k),'/',len(p),'| luôn trễ',sum(v==1 for v in p.values()),'| N nhỏ nhất của ảnh luôn trễ',min(key(i) for i in p if p[i]==1),'| N lớn nhất của ảnh không trễ',max(key(i) for i in p if p[i]==0))
