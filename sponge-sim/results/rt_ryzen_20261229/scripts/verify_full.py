"""Tính lại độc lập từ raw (không import analyze.py) rồi so với JSON phân tích; thêm kiểm dữ liệu."""
import json, sys, statistics as st, math
from collections import defaultdict, Counter
from pathlib import Path
B=Path('/mnt/c/Data/rt_ryzen_backup_20261229'); R=B/'full-01_copy/full-01'; DL=1000/30
def q(v,p):
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1); return v[f]+(v[c]-v[f])*(k-f)
bad=0; nchk=0
for d in ('cores5/rt25','cores5/rt01','cores5/allocv8','cores4/rt25','cores4/rt01','cores1/allocv5'):
    J=json.loads((B/'analysis'/(d.replace('/','_')+'.json')).read_text()); g=defaultdict(list); cnt=Counter(); neg=0; sumbad=0; nin=defaultdict(set); kinds=Counter(); spikes=[]
    for l in open(R/d/'run/raw.jsonl'):
        r=json.loads(l); kinds[r['kind']]+=1
        if r['kind']!='frame': continue
        a=r['method'] or r['arm']; a={'clean_a':'clean','clean_b':'clean','reuse_a':'clean_reuse','reuse_b':'clean_reuse'}.get(a,a)
        c=f"{r['backend']}|{r['cap']}"; g[c,a].append(r['total_ns']/1e6); cnt[c,r['arm'],r['seed'],r['image_id']]+=1
        s=sum(r[k] for k in ('pre_ns','fwd_ns','dec_ns','flt_ns','nms_ns')); sumbad+=abs(s-r['total_ns'])>5e4; nin[r['arm'],r['seed'],r['image_id'],c].add(r['nms_input'])
        nonnms=(r['total_ns']-r['nms_ns'])/1e6
        if d!='cores1/allocv5' and nonnms>DL: spikes.append((c,r['arm'],round(nonnms,1)))
    for (c,a),v in g.items():
        o=J['cells'][c]['clean'] if a=='clean' else J['cells'][c]['arms'][a]
        for k,x in dict(p50_ms=q(v,.5),p95_ms=q(v,.95),p99_ms=q(v,.99),max_ms=max(v),dmr=sum(x>DL for x in v)/len(v)).items():
            nchk+=1; bad+=abs(x-o[k])>1e-6
    print(d,dict(kinds),'số lần/ô',set(cnt.values()),'tổng công đoạn lệch >50us:',sumbad,'số vào NMS không ổn định:',sum(len(s)>1 for s in nin.values()),'khung có phần NGOÀI NMS > 33,3 ms:',len(spikes),spikes[:12])
print('so khớp',nchk,'giá trị, lệch',bad)
# khung trễ theo ảnh
for d in ('cores5/rt25','cores4/rt25','cores5/rt01','cores4/rt01'):
    im=defaultdict(list)
    for l in open(R/d/'run/raw.jsonl'):
        r=json.loads(l)
        if r['kind']=='frame' and r['arm']=='overload_img' and r['backend']=='torch_pure' and r['cap'] is None: im[r['image_id']].append((r['total_ns']/1e6>DL,r['nms_input']))
    p=[sum(x[0] for x in v)/len(v) for v in im.values()]; print(d,'ảnh có DMR=100%:',sum(x==1 for x in p),'0%:',sum(x==0 for x in p),'giữa:',sum(0<x<1 for x in p),'N nhỏ nhất của ảnh trễ:',min((v[0][1] for v in im.values() if v[0][0]),default=None),'N lớn nhất của ảnh kịp:',max(v[0][1] for v in im.values() if not v[0][0]))
