"""POST HOC: khung có phần ngoài NMS kéo dài bất thường (> trung vị cùng backend/cap/bộ + 5 ms) so với nhật ký hệ thống."""
import json, statistics as st, bisect, re
from collections import Counter, defaultdict
A='/mnt/c/Data/rt_ryzen_backup_20261229/'
J=[]
for l in open(A+'journal_unix.txt',errors='replace'):
    m=re.match(r'(\d+\.\d+) \S+ ([^\[:]+)',l)
    if m: J.append((float(m[1]),m[2],l.strip()[:150]))
T=[j[0] for j in J]
allw=[]
for d in ('cores5/rt25','cores5/rt01','cores5/allocv8','cores4/rt25','cores4/rt01'):
    F=[r for r in map(json.loads,open(A+'full-01_copy/full-01/'+d+'/run/raw.jsonl')) if r['kind']=='frame']
    g=defaultdict(list)
    for r in F: g[r['backend'],r['cap']].append(r['total_ns']-r['nms_ns'])
    med={k:st.median(v) for k,v in g.items()}
    S=[(i,r) for i,r in enumerate(F) if r['total_ns']-r['nms_ns']>med[r['backend'],r['cap']]+5e6]
    dur=F[-1]['wall_utc']-F[0]['wall_utc']
    base=st.mean(any(True for _ in range(bisect.bisect_left(T,F[0]['wall_utc']+dur*k/20000-1),bisect.bisect_right(T,F[0]['wall_utc']+dur*k/20000+1))) for k in range(20000))
    near=0
    print('##',d,len(F),'khung; dài bất thường:',len(S),'; backend',Counter(r['backend'] for _,r in S),'; nhánh',Counter(r['arm'] for _,r in S),'; backend trước đó',Counter((F[i-1]['backend'],F[i-1]['cap']) for i,_ in S).most_common(4))
    print('   pos',Counter(r['pos'] for _,r in S),'rep',Counter(r['rep'] for _,r in S).most_common(5))
    for i,r in S:
        t=r['wall_utc']; a,b=bisect.bisect_left(T,t-1),bisect.bisect_right(T,t+1); near+=b>a; allw.append(t)
        ex=(r['total_ns']-r['nms_ns']-med[r['backend'],r['cap']])/1e6
        print('  ',round(t-F[0]['wall_utc'],1),'s mod60',round(t%60,1),r['arm'],r['backend'],r['cap'],'+%.1f ms'%ex,'pre %.1f fwd %.1f dec %.1f'%(r['pre_ns']/1e6,r['fwd_ns']/1e6,r['dec_ns']/1e6),[J[k][1] for k in range(a,b)][:4])
    print('   có dòng nhật ký trong ±1 s:',near,'/',len(S),'; tỷ lệ nền theo thời gian ngẫu nhiên: %.3f'%base)
