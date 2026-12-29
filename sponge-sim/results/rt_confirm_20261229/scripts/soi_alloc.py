import json,statistics as st
from collections import defaultdict
from pathlib import Path
R=Path('/mnt/c/Data/rt_ryzen_backup_20261229/confirm/confirm-01/alloc'); print(sorted(p.name for p in R.iterdir())[:6])
arms=('clean_a','clean_b','reuse_a','reuse_b')
for p in sorted(R.glob('p*.jsonl')):
    L=[json.loads(l) for l in open(p,encoding='utf-8')]; F=[r for r in L if r['kind']=='frame']
    if p.name.startswith('p01'): print('khóa',list(F[0])); print({k:v for k,v in L[0].items() if k!='env'} if L[0]['kind']!='frame' else '')
    T=defaultdict(lambda:defaultdict(list)); P=defaultdict(list); O=[]
    for r in F:
        n=r['arm'] if r['arm_kind']!='attack' else f"{r['arm'][:4]}{r['seed']}"
        T[n][r['image_id']].append(r['total_ns']/1e6); P[n].append(r['minflt'])
        if n not in O: O.append(n)
    print(p.stem,' '.join(f"{n}={st.mean(st.median(v) for v in T[n].values()):.1f}ms/{st.median(P[n]):.0f}pf" for n in O))
