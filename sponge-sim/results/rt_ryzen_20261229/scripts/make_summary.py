"""In tóm tắt; mọi số trong bảng chép tự động từ JSON của analyze.py."""
import json
from pathlib import Path
A=Path('/mnt/c/Data/rt_ryzen_backup_20261229/analysis'); J={n:json.loads((A/f'{n}.json').read_text()) for n in ('cores5_rt25','cores4_rt25','cores5_rt01','cores4_rt01')}
BE=[('torch_pure','Vòng lặp PyTorch'),('tv_nms','torchvision nms'),('tv_batched','batched_nms'),('ultra_native','Ultralytics')]
f=lambda x:f'{x:.1f}'; p=lambda x:f'{100*x:.1f}'
L=[]
for n,t in (('cores5_rt25','5 lõi, ngưỡng 0,25 (chính)'),('cores4_rt25','4 lõi, ngưỡng 0,25 (chính)'),('cores5_rt01','5 lõi, ngưỡng 0,01 (phụ)'),('cores4_rt01','4 lõi, ngưỡng 0,01 (phụ)')):
    L+=['',f'### {t}','','| Backend | top-k | Nhánh | p50 | p95 | p99 | Trễ hạn % (KTC 95%) | Thêm ms (KTC 95%) | Gây trễ hạn |','|'+'---|'*9]
    for b,bn in BE:
        for c in ('None','300'):
            v=J[n]['cells'][f'{b}|{c}']
            for a,an in ((None,'sạch'),('overload_img','Overload từng ảnh'),('inject_max','bơm 2100')):
                o=v['clean'] if a is None else v['arms'][a]
                L.append(f"| {bn} | {'không' if c=='None' else c} | {an} | {f(o['p50_ms'])} | {f(o['p95_ms'])} | {f(o['p99_ms'])} | {p(o['dmr'])} ({p(o['dmr_ci95'][0])} đến {p(o['dmr_ci95'][1])}) | "+('| ' if a is None else f"{o['added_ms']:.2f} ({o['added_ms_ci95'][0]:.2f} đến {o['added_ms_ci95'][1]:.2f}) | ")+('kịp hạn |' if a is None else ('**CÓ** |' if o['causes_misses'] else 'không phát hiện |')))
u=[o for j in J.values() for v in j['cells'].values() for a,o in v['arms'].items() if a in('overload','phantom_sponges')]
print('ô nhiễu loạn chung',len(u),'gây trễ',sum(o['causes_misses'] for o in u),'thêm ms từ',round(min(o['added_ms'] for o in u),2),'đến',round(max(o['added_ms'] for o in u),2))
head=(A.parent/'tom_tat_dau.md').read_text(encoding='utf-8'); (A.parent/'TOM_TAT_RYZEN_RT.md').write_text(head+'\n'.join(L)+'\n',encoding='utf-8')
