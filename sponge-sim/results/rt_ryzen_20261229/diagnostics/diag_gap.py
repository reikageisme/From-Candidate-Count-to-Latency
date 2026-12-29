"""CHẨN ĐOÁN KHÁM PHÁ: khoảng hở của total_ns ở allocv5. Hai biến thể xen kẽ: 'nhu_cu' (tensor trung gian được giải phóng khi hàm kết thúc, trong đồng hồ) và 'giu' (giữ tensor sống qua lúc dừng đồng hồ)."""
import importlib.util, json, os, random, sys, time, gc
from pathlib import Path
SIM=Path(os.environ['REPO'])/'sponge-sim'; sys.path.insert(0,str(SIM/'src'))
s=importlib.util.spec_from_file_location('rt',SIM/'studies/rt_deadline/run.py'); rt=importlib.util.module_from_spec(s); s.loader.exec_module(rt)
out=Path(sys.argv[1])
from sponge_sim import hw, timing, provenance as pv
cpus=hw.profiles(hw.cpu_topology())['P1_cpu2']; hw.pin(cpus)
import torch
torch.set_num_interop_threads(1); torch.set_num_threads(len(cpus))
from sponge_sim.backends import BACKENDS
from sponge_sim.cohorts import REPO
class W:
    def write(self,r): pass
M=rt.load_v5s(rt.CONFIG,W()); b=BACKENDS['tv_nms']
data=REPO/'outputs/datasets/coco_val2017_extended'; names={i['id']:i['file_name'] for i in json.loads((data/'instances_subset.json').read_text())['images']}
w=timing.JsonlWriter(out); rng=random.Random(7)
for image_id in rt.image_ids(10):
    _,clean=M['open'](data/'images'/names[image_id]); arms=[None,'reuse',('overload',0),('overload',1),('phantom_sponges',0),('phantom_sponges',1)]; rng.shuffle(arms)
    for arm in arms:
        x=clean if arm=='reuse' else (clean+(torch.zeros_like(clean[0]) if arm is None else M['pert'][arm])[None]).clamp(0,1)
        for rep in range(-2,16):
            keep={}; v='giu' if (rep+image_id)%2 else 'nhu_cu'; mk=[]
            def full():
                with torch.no_grad(): r=M['predict'](x)
                d=M['decode'](r); a,_=pv.tau_filter(d,.25,None); o=b.run(b.prepare(a[:,:4],a[:,4],a[:,5],80),.45); mk.append(time.perf_counter_ns())
                if v=='giu': keep['x']=(r,d,a)
                return o
            f0=rt.faults(); t=timing.timed(full)[0]; f1=rt.faults(); end=t['t_start_ns']+t['ns']; z=time.perf_counter_ns(); keep.clear(); rel=time.perf_counter_ns()-z
            if rep>=0: w.write(dict(image_id=image_id,arm=str(arm),rep=rep,v=v,total_ns=t['ns'],gap_ns=end-mk[0],release_ns=rel,minflt=f1[0]-f0[0]))
w.close()
