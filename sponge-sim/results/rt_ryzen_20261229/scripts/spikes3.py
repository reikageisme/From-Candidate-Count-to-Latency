"""POST HOC: tỷ lệ khung dài bất thường theo lời gọi liền trước, theo backend hiện tại, theo độ dài đoạn nối tiếp (NMS) ngay trước."""
import json, statistics as st
from collections import Counter, defaultdict
A='/mnt/c/Data/rt_ryzen_backup_20261229/full-01_copy/full-01/'
N=Counter();S=Counter();NB=Counter();SB=Counter();ND=Counter();SD=Counter();pred=defaultdict(Counter);NX=Counter();SX=Counter()
sx=[]
def b(x): return '<0,5' if x<.5 else '0,5-3' if x<3 else '3-10' if x<10 else '10-60' if x<60 else '>60'
for d in ('cores5/rt25','cores5/rt01','cores5/allocv8','cores4/rt25','cores4/rt01'):
    F=[r for r in map(json.loads,open(A+d+'/run/raw.jsonl')) if r['kind']=='frame']; g=defaultdict(list)
    for r in F: g[r['backend'],r['cap']].append(r['total_ns']-r['nms_ns'])
    med={k:st.median(v) for k,v in g.items()}
    for p,r in zip(F,F[1:]):
        if (p['image_id'],p['arm'],p['seed'])!=(r['image_id'],r['arm'],r['seed']): continue
        c=(r['backend'],str(r['cap'])); q=(p['backend'],str(p['cap'])); hit=r['total_ns']-r['nms_ns']>med[r['backend'],r['cap']]+5e6
        k=b(p['nms_ns']/1e6); pred[c][q]+=1; N[q]+=1;S[q]+=hit;NB[c]+=1;SB[c]+=hit;ND[k]+=1;SD[k]+=hit; NX[c,k]+=1; SX[c,k]+=hit
print('theo lời gọi trước'); [print('  ',q,S[q],'/',N[q]) for q in N]
print('theo backend hiện tại'); [print('  ',q,SB[q],'/',NB[q]) for q in NB]
print('theo độ dài NMS của lời gọi trước (ms)'); [print('  ',k,SD[k],'/',ND[k],'= %.1f trên 100k'%(1e5*SD[k]/ND[k])) for k in ('<0,5','0,5-3','3-10','10-60','>60')]
print('lời gọi trước của từng backend (vì khối Latin vòng)'); [print('  ',c,dict(pred[c])) for c in pred]
print('chỉ khi NMS trước >3 ms, theo backend hiện tại'); [print('  ',c,sum(SX[c,k] for k in('3-10','10-60','>60')),'/',sum(NX[c,k] for k in('3-10','10-60','>60'))) for c in NB]
