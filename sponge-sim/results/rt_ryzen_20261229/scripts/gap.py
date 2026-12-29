"""POST HOC: allocv5, phần total_ns không thuộc công đoạn nào."""
import json, statistics as st
from collections import defaultdict
F=[r for r in map(json.loads,open('/mnt/c/Data/rt_ryzen_backup_20261229/full-01_copy/full-01/cores1/allocv5/run/raw.jsonl')) if r['kind']=='frame']
S=('pre_ns','fwd_ns','dec_ns','flt_ns','nms_ns'); gap=lambda r:(r['total_ns']-sum(r[s] for s in S))/1e6
g=defaultdict(list); q=defaultdict(list)
for r in F: g[r['arm_kind']].append(gap(r)); q[round(r['minflt'],-3)].append(gap(r))
for k,v in g.items(): print(k,len(v),'tb %.3f trung vị %.3f p95 %.3f max %.3f'%(st.mean(v),st.median(v),sorted(v)[int(.95*len(v))],max(v)))
for k,v in sorted(q.items()): 
    if len(v)>100: print('fault',k,len(v),'gap trung vị %.3f'%st.median(v))
for d in ('cores5/rt25','cores5/allocv8'):
    v=[gap(r) for r in map(json.loads,open('/mnt/c/Data/rt_ryzen_backup_20261229/full-01_copy/full-01/'+d+'/run/raw.jsonl')) if r['kind']=='frame']; print(d,'trung vị %.4f max %.4f'%(st.median(v),max(v)))
