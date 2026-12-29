"""POST HOC (viết sau khi thấy kết quả): page fault và thời gian theo đơn vị (ảnh × nhánh) ở allocv5."""
import json, statistics as st
from collections import defaultdict, Counter
U=[];cur=None
for l in open('/mnt/c/Data/rt_ryzen_backup_20261229/full-01_copy/full-01/cores1/allocv5/run/raw.jsonl'):
    r=json.loads(l)
    if r['kind']!='frame': continue
    key=(r['image_id'],r['arm'],r['seed'])
    if key!=cur: U.append((key,r['arm_kind'],[])); cur=key
    U[-1][2].append(r)
S=('pre','fwd','dec','flt','nms'); m=lambda x:st.median(x)
print('đơn vị',len(U)); f=[r['minflt'] for u in U for r in u[2]]; print('mức page fault phổ biến',Counter(round(x,-2) for x in f).most_common(12))
within=[max(r['minflt'] for r in u[2])-min(r['minflt'] for r in u[2]) for u in U]; print('đơn vị có số fault đổi >500 giữa các lần lặp:',sum(w>500 for w in within))
G=defaultdict(list)
for i,u in enumerate(U):
    g={'clean':'sạch bản sao','clean_reuse':'sạch dùng lại'}.get(u[1]) or u[0][1]
    r=u[2]; G[g].append(dict(pf=m([x['minflt'] for x in r]),tot=m([x['total_ns'] for x in r])/1e6,**{s:m([x[s+'_ns'] for x in r])/1e6 for s in S},rest=m([x['total_ns']-sum(x[s+'_ns'] for s in S) for x in r])/1e6,prev=U[i-1][1] if i else None))
for g,v in G.items():
    print(g,len(v),'| fault mức:',Counter(round(x['pf'],-3) for x in v).most_common(5),'| trung bình ms:',{k:round(st.mean(x[k] for x in v),2) for k in ('tot','fwd','dec','flt','nms','rest')})
allu=[x for v in G.values() for x in v]
for lv,_ in Counter(round(x['pf'],-3) for x in allu).most_common(6):
    w=[x for x in allu if round(x['pf'],-3)==lv]; print('mức fault',lv,'n',len(w),'forward trung vị',round(m([x['fwd'] for x in w]),1))
import math
def rank(v):
    o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[o[j+1]]==v[o[i]]: j+=1
        for k in range(i,j+1): r[o[k]]=(i+j)/2
        i=j+1
    return r
a,b=rank([x['pf'] for x in allu]),rank([x['fwd'] for x in allu]); ma,mb=st.mean(a),st.mean(b)
print('Spearman fault~forward',round(sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b)),3))
for g,v in G.items(): print(g,'tỷ lệ đơn vị fault = 0:',sum(x['pf']==0 for x in v),'/',len(v),'; forward ở mức chậm (> 275 ms):',round(sum(x['fwd']>275 for x in v)/len(v),2),'; min-max fwd',round(min(x['fwd'] for x in v),1),round(max(x['fwd'] for x in v),1))
b=lambda i:i//14
for h in (0,1): 
    w=defaultdict(list)
    for i,u in enumerate(U):
        if (i*2//len(U))==h: w[u[1]].append(m([x['total_ns'] for x in u[2]])/1e6)
    print('nửa',h+1,{k:round(st.mean(v),1) for k,v in w.items()})
