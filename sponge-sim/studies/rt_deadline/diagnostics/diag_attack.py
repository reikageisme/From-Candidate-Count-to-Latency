import sys, json, importlib.util, random, time, numpy as np
from pathlib import Path
import torch
SIM=Path.home()/'ws/repo_rt/sponge-sim'; sys.path.insert(0,str(SIM/'src'))
s=importlib.util.spec_from_file_location('g',SIM/'studies/rt_deadline/gen_attacks.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
from ultralytics import YOLO
from sponge_sim.attacks_provenance import load_image_canvas
from sponge_sim.cohorts import REPO
torch.set_num_threads(4); C=dict(g.CONFIG)
m=YOLO(str(REPO/'yolov8n.pt')).model.eval().float(); m.requires_grad_(False)
fs=sorted((REPO/'outputs/datasets/coco128/images/train2017').glob('*.jpg')); o=fs[:]; random.Random(20775).shuffle(o)
ims=[load_image_canvas(p,320) for p in o]
def N(x,p,t=.25):
    with torch.no_grad(): return int((g.scores_of(g.forward(m,(x+p[None]).clamp(0,1)))>t).sum())
Z=torch.zeros(3,320,320)
print('A. one image repeated 122 steps (is the optimiser able to raise N at all?)')
sel=[x for x in ims[:14] if N(x,Z)>0][:5]
for i,x in enumerate(sel):
    a,_,_=g.optimise(m,[x]*122,'overload',C); b,_,_=g.optimise(m,[x]*41,'phantom_sponges',C)
    print(i,'clean',N(x,Z),'overload',N(x,a),'(l2 %.1f)'%a.norm(),'phantom',N(x,b),'(l2 %.1f)'%b.norm(),flush=True)
print('B. gradient magnitude of the two Phantom terms on clean images (l1*margin vs l2*area)')
r=[]
for x in ims[:30]:
    p=Z.clone().requires_grad_(True); raw=g.forward(m,(x+p[None]).clamp(0,1)); s_=g.scores_of(raw); tg=raw[0,4+8]
    L1=(.25-tg[s_<.25]).clamp(min=0).sum()/s_.numel(); A=g.box_area_loss(raw,320,.25)
    if A is None: continue
    g1,=torch.autograd.grad(L1,p,retain_graph=True); g2,=torch.autograd.grad(10*A,p); r.append((float(g1.abs().mean()),float(g2.abs().mean()),float((g1.sign()==(g1+g2).sign()).float().mean())))
r=np.array(r); print('mean|grad| margin %.2e area %.2e ratio %.0f ; sign of total agrees with margin %.2f'%(r[:,0].mean(),r[:,1].mean(),(r[:,1]/r[:,0]).mean(),r[:,2].mean()))
print('C. objective actually moves in the right direction for the STORED universal perturbations, first 60 train images')
for f in ('overload_seed0','phantom_sponges_seed0'):
    q=torch.from_numpy(np.load(Path.home()/f'ws/repo_rt/runs/rt/attacks_v8n320/{f}.npy')); fn=g.overload_objective if f[0]=='o' else g.phantom_objective
    with torch.no_grad(): d=[(float(fn(g.forward(m,x),C)),float(fn(g.forward(m,(x+q[None]).clamp(0,1)),C))) for x in ims[:60]]
    d=np.array(d); print(f,'objective clean %.3f attacked %.3f'%tuple(d.mean(0)),'moved the intended way on %d/60'%int(((d[:,1]>d[:,0]) if f[0]=='o' else (d[:,1]<d[:,0])).sum()))
