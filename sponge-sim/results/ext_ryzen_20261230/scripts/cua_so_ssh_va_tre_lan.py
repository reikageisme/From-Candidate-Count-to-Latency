import json,sys
from collections import defaultdict
from statistics import median,mean
from datetime import datetime,timezone
S=sys.argv[1].rstrip('/')+'/'                       # thư mục ext-01 đã giải nén
rd=lambda p:map(json.loads,open(S+p,encoding='utf-8'))
t0=datetime(2026,12,30,9,16,0,tzinfo=timezone.utc).timestamp()
W=[r for r in rd('v5s_2/run/raw.jsonl') if r['kind']=='frame']
x=[r for r in W if t0<=r['wall_utc']<=t0+15]
print('khung trong cua so SSH',len(x),{(r['backend'],r['cap'],r['arm']) for r in x})
cell=defaultdict(list)
for r in W: cell[r['backend'],r['cap'],r['arm'],r['image_id']].append(r['total_ns']/1e6)
dev=[r['total_ns']/1e6-median(cell[r['backend'],r['cap'],r['arm'],r['image_id']]) for r in x]
print('lech so voi trung vi cung o: max %.2f min %.2f; tre %d'%(max(dev),min(dev),sum(r['total_ns']/1e6>1000/30 for r in x)))
# thoi gian NMS overload / bom
for p in('v5s_1','v5s_2'):
    d=defaultdict(list)
    for r in rd(p+'/run/raw.jsonl'):
        if r['kind']=='frame' and r['cap'] is None: d[r['backend'],r['arm']].append(r['nms_ns']/1e6)
    print(p,{b:round(100*median(d[b,'overload_img'])/median(d[b,'inject_max']),1) for b in('torch_pure','tv_nms','tv_batched','ultra_native')})
# camera: khung NMS<=han rieng le nhung van hong do khung truoc
for p,T in(('p8_5',1000/30),('p8_4',1000/30),('p5_5',1000/30),('p5_5_15',2000/30)):
    d=defaultdict(lambda:[0,0,0])
    for r in rd(p+'/run/raw.jsonl'):
        if r['kind']=='paced' and r['cap'] is None and r['arm']=='overload_img':
            own=(r['end_ns']-r['start_ns'])/1e6>T; hong=r['end_ns']-r['arrival_ns']>r['period_ns']
            d[r['backend']][0]+=1; d[r['backend']][1]+=own; d[r['backend']][2]+=hong and not own
    print(p,{b:dict(khung=v[0],tu_no_tre=round(100*v[1]/v[0],1),tre_lan=round(100*v[2]/v[0],1)) for b,v in d.items()})
