"""POST HOC: khung mà phần NGOÀI NMS đã vượt 33,3 ms (trễ không do NMS)."""
import json
from collections import Counter
n=Counter();s=[]
for d in ('cores5/rt25','cores5/rt01','cores4/rt25','cores4/rt01'):
    prev=None
    for l in open('/mnt/c/Data/rt_ryzen_backup_20261229/full-01_copy/full-01/'+d+'/run/raw.jsonl'):
        r=json.loads(l)
        if r['kind']!='frame': continue
        n[r['arm']]+=1
        if (r['total_ns']-r['nms_ns'])/1e6>1000/30: s.append((d,r['image_id'],r['arm'],r['backend'],r['cap'],'pre',round(r['pre_ns']/1e6,1),'fwd',round(r['fwd_ns']/1e6,1),'trước đó',prev and (prev['backend'],prev['cap'],round(prev['total_ns']/1e6))))
        prev=r
for x in s: print(*x)
print(len(s),'/',sum(n.values()),Counter(x[2] for x in s),{k:n[k] for k in ('inject_max','clean_a')},'ngay sau vòng lặp torch_pure không cap:',sum(x[-1] is not None and x[-1][0]=='torch_pure' and x[-1][1] is None for x in s))
