# TRAIN images only (coco128). How many optimiser steps does a per-image attack need? No timing is measured for the paper.
import sys, importlib.util, random, time, numpy as np
from pathlib import Path
import torch
SIM=Path.home()/'ws/repo_rt/sponge-sim'; sys.path.insert(0,str(SIM/'src'))
s=importlib.util.spec_from_file_location('g',SIM/'studies/rt_deadline/gen_attacks.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
from ultralytics import YOLO
from sponge_sim.attacks_provenance import load_image_canvas
from sponge_sim import provenance as pv
from sponge_sim.cohorts import REPO
torch.set_num_threads(4); C=dict(g.CONFIG); m=YOLO(str(REPO/'yolov8n.pt')).model.eval().float(); m.requires_grad_(False)
fs=sorted((REPO/'outputs/datasets/coco128/images/train2017').glob('*.jpg')); random.Random(20775).shuffle(fs)
print('same tensor as runner preprocessing:', all(torch.equal(load_image_canvas(f,320),pv.load_image(f)) for f in fs[:10]))
def N(x,p):
    with torch.no_grad(): return int((g.scores_of(g.forward(m,(x+p[None]).clamp(0,1)))>.25).sum())
K=(10,20,40,80,160); R=[]; t=time.time()
for f in fs[:24]:
    x=load_image_canvas(f,320); row=[N(x,torch.zeros(3,320,320))]
    for k in K:
        p,st,sk=g.optimise(m,[x]*k,'overload',C); row.append(N(x,p)); l2=float(p.norm())
    R.append(row+[l2])
R=np.array(R); print('images',len(R),'skipped (no detection)',int((R[:,0]==0).sum()),'%.0fs'%(time.time()-t))
print('steps      clean',*K); 
for q in (.1,.5,.9): print('q%.1f N'%q,np.quantile(R[:,:-1],q,axis=0).round(0).tolist())
print('L2 at %d steps: median %.1f max %.1f'%(K[-1],np.median(R[:,-1]),R[:,-1].max()))
