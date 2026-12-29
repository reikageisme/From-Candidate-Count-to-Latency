import json
from pathlib import Path
A=Path('/mnt/c/Data/rt_ryzen_backup_20261229/confirm/analysis'); N={'torch_pure':'Vòng lặp PyTorch','tv_nms':'torchvision nms','tv_batched':'batched_nms','ultra_native':'Ultralytics'}
L=[]
for lv in(5,4):
    J={e:json.load(open(A/f'cores{lv}_{e}.json',encoding='utf-8')) for e in('yen','thuong')}
    L+=[f'\n### {lv} lõi\n','| Backend | top-k | Nhánh | YÊN p50 / p99 | YÊN thêm ms (KTC 95%) | YÊN trễ hạn % (KTC 95%) | THƯỜNG trễ hạn % (KTC 95%) | Gây trễ hạn (YÊN / THƯỜNG) |','|---|---|---|---|---|---|---|---|']
    for b in N:
        for c in('None','300'):
            q,o=(J[e]['cells'][f'{b}|{c}'] for e in('yen','thuong')); cap='không' if c=='None' else c
            L.append(f"| {N[b]} | {cap} | sạch | {q['clean']['p50_ms']:.1f} / {q['clean']['p99_ms']:.1f} | | {100*q['clean']['dmr']:.2f} | {100*o['clean']['dmr']:.2f} | kịp hạn / kịp hạn |")
            assert q['clean']['dmr']<=.01 and o['clean']['dmr']<=.01
            for a,n in(('overload_img','Overload từng ảnh'),('inject_max','bơm 2100')):
                x,y=q['arms'][a],o['arms'][a]; f=lambda z:f"{100*z['dmr']:.2f} ({100*z['dmr_ci95'][0]:.2f} đến {100*z['dmr_ci95'][1]:.2f})"; v=lambda z:'**CÓ**' if z['causes_misses'] else 'không phát hiện'
                L.append(f"| {N[b]} | {cap} | {n} | {x['p50_ms']:.1f} / {x['p99_ms']:.1f} | {x['added_ms']:.2f} ({x['added_ms_ci95'][0]:.2f} đến {x['added_ms_ci95'][1]:.2f}) | {f(x)} | {f(y)} | {v(x)} / {v(y)} |")
open(A.parent/'bang.md','w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n'); print('\n'.join(L))
for e in J: print(e,'A/A',{k:round(v['aa_median_ratio'],4) for k,v in J[e]['cells'].items() if 'aa_median_ratio' in v} or list(J[e]['cells']['tv_nms|None']))
