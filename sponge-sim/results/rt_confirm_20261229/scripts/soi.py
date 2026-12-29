import json,statistics as st
from collections import defaultdict
from pathlib import Path
B=Path('/mnt/c/Data/rt_ryzen_backup_20261229'); R=B/'confirm/confirm-01'; Z=json.load(open(B/'confirm/analysis/summary.json',encoding='utf-8'))
print('KHÓA summary',list(Z))
print('== THƯỜNG trừ YÊN (điểm %)')
for k,v in Z['env_difference'].items():
    if abs(v['diff'])>0 : print(k,{a:([round(100*x,2) for x in b] if isinstance(b,list) else round(100*b,2) if isinstance(b,float) else b) for a,b in v.items()})
print('== khung trễ ở kernel thư viện: do NMS hay công đoạn khác?')
D=1e9/30
for f in sorted(R.glob('cores*/*/run/raw.jsonl')):
    F=[json.loads(l) for l in open(f,encoding='utf-8')]; F=[r for r in F if r['kind']=='frame']; med=defaultdict(list)
    for r in F:
        for s in('pre_ns','fwd_ns','dec_ns','flt_ns','nms_ns'): med[r['backend'],r['cap'],r['arm'],s].append(r[s])
    med={k:st.median(v) for k,v in med.items()}; late=[]; prev=None
    for i,r in enumerate(F):
        if r['backend']!='torch_pure' and r['total_ns']>D:
            ex={s[:-3]:round((r[s]-med[r['backend'],r['cap'],r['arm'],s])/1e6,1) for s in('pre_ns','fwd_ns','dec_ns','flt_ns','nms_ns')}; p=F[i-1]
            late.append((r['backend'],r['cap'],r['arm'],round(r['total_ns']/1e6,1),'dư ms',ex,'NMS trước',round(p['nms_ns']/1e6,1),'fault',r['minflt'],'csw',r.get('nivcsw')))
    print(f.parts[-4],f.parts[-3],len(late)); [print('   ',*x) for x in late]
print('khóa khung',list(F[0]))
