"""Tính lại độc lập ước lượng điểm phiên A36 từ raw; thêm mô tả trôi (thăm dò)."""
import json,statistics as st
from collections import defaultdict
def q(v,p): v=sorted(v);k=(len(v)-1)*p;i=int(k);return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(k-i)
n=bad=0
for a in('lon1','lon4'):
    J=json.load(open(f'/mnt/c/Data/a36_prep/pt/{a}.json',encoding='utf-8')); R=[json.loads(l) for l in open(f'/mnt/c/Data/a36_prep/a36-02/{a}/raw.jsonl',encoding='utf-8')]; T=defaultdict(lambda:defaultdict(list))
    for r in R:
        if r['kind']=='frame': T[f"{r['backend']}|{r['cap']}",r['arm']][r['image_id']].append(r['total_ns']/1e6)
    for c,cell in J['cells'].items():
        A,B=T[c,'clean_a'],T[c,'clean_b']; m={i:(st.median(A[i])+st.median(B[i]))/2 for i in A}; cl={i:A[i]+B[i] for i in A}
        for k in('clean','overload_img','inject_max'):
            S=cl if k=='clean' else T[c,k]; o=cell['clean'] if k=='clean' else cell['arms'][k]; al=[x for v in S.values() for x in v]
            P=[(q(al,.5),o['p50_ms']),(q(al,.95),o['p95_ms']),(q(al,.99),o['p99_ms']),(sum(x>200 for x in al)/len(al),o['dmr'])]+([(st.mean(st.median(S[i])-m[i] for i in S),o['added_ms'])] if k!='clean' else [])
            for x,y in P: n+=1; bad+=abs(x-y)>1e-9*max(1,abs(x))
    ref=[r['ref_ms'] for r in R if r['kind']=='reference']; mm=st.median(ref); print(a,'tham chiếu ms',[round(x,2) for x in ref],'| so với trung vị %:',[round(100*(x/mm-1),1) for x in ref])
    late=defaultdict(int)
    for (c,k),S in T.items():
        for i,v in S.items():
            if any(x>200 for x in v): late[c,k]+=1
    print('  số ảnh có ít nhất một khung trễ:',dict(late))
    F=[r for r in R if r['kind']=='frame']; M=defaultdict(list)
    for r in F: M[r['minflt']>0].append(r['fwd_ns']/1e6)
    print('  khung có page fault',len(M[True]),'/',len(F),'| trung vị công đoạn sạch ms',{s:round(st.median(r[s]/1e6 for r in F if r['arm_kind']=='clean'),2) for s in('pre_ns','fwd_ns','dec_ns','flt_ns','nms_ns')})
    for c in('torch_pure|None','tv_nms|None'): print('  NMS trung vị',c,{k:round(st.median(r['nms_ns']/1e6 for r in F if r['arm']==k and f"{r['backend']}|{r['cap']}"==c),2) for k in('clean_a','overload_img','inject_max')})
print(n-bad,'/',n,'khớp')
