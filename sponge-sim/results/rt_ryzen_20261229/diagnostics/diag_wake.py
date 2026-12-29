"""CHẨN ĐOÁN KHÁM PHÁ (sau khi thấy kết quả full-01, không thuộc PREREG). Giả thuyết: co ảnh/forward thỉnh thoảng kéo dài khi lời gọi trước có đoạn nối tiếp vài ms,
vì luồng OpenMP đã ngủ và thức dậy muộn. Xen kẽ ngẫu nhiên hai điều kiện: trước khi bấm giờ co ảnh + forward, KHÔNG làm gì (ngan) hoặc chạy NMS thư viện trên 2100 hộp rời nhau (dai, ~7 ms).
Ghi thêm schedstat của mọi luồng: thời gian chạy và thời gian XẾP HÀNG chờ CPU trong lúc bấm giờ. Chạy hai chính sách: mặc định và OMP_WAIT_POLICY=ACTIVE."""
import importlib.util, json, os, random, sys, time, zlib, gc
from pathlib import Path
SIM=Path(os.environ['REPO'])/'sponge-sim'; sys.path.insert(0,str(SIM/'src'))
s=importlib.util.spec_from_file_location('rt',SIM/'studies/rt_deadline/run.py'); rt=importlib.util.module_from_spec(s); s.loader.exec_module(rt)
out,n=Path(sys.argv[1]),int(sys.argv[2])
from sponge_sim import hw, inject, timing, provenance as pv
cpus=hw.profiles(hw.cpu_topology())['P1_cpu2']; hw.pin(cpus)
import torch
torch.set_num_interop_threads(1); torch.set_num_threads(len(cpus))
from sponge_sim.backends import BACKENDS
from sponge_sim.cohorts import REPO
class W:
    def write(self,r): pass
M=rt.load_v8n({**rt.CONFIG,'clean_only':True,'img_attacks_dir':None},W())
data=REPO/'outputs/datasets/coco_val2017_extended'; names={i['id']:i['file_name'] for i in json.loads((data/'instances_subset.json').read_text())['images']}
frame,img=M['open'](data/'images'/names[rt.image_ids(1)[0]])
inj,_=inject.make(2100,'disjoint',1100+zlib.crc32(b'2100|2100|80|disjoint')%100000,anchors=2100,tau=.25,nc=80)
b=BACKENDS['tv_nms']; act,_=pv.tau_filter(inj,.25,None)
def ss():
    d={}
    for t in os.listdir('/proc/self/task'):
        try: r=open(f'/proc/self/task/{t}/schedstat').read().split(); d[t]=(int(r[0]),int(r[1]),int(r[2]))
        except OSError: pass
    return d
w=timing.JsonlWriter(out); w.write(dict(kind='info',cpus=cpus,threads=torch.get_num_threads(),env={k:os.environ.get(k) for k in('OMP_WAIT_POLICY','GOMP_SPINCOUNT','MALLOC_MMAP_THRESHOLD_')},n=n))
def call():
    x=M['pre'](frame); a=time.perf_counter_ns()
    with torch.no_grad(): M['predict'](img)
    return a
for _ in range(30): call()
order=['ngan','dai']*n; random.Random(5).shuffle(order); gc.disable(); last=None
for i,c in enumerate(order):
    t=time.perf_counter_ns()
    if c=='dai': b.run(b.prepare(act[:,:4],act[:,4],act[:,5],80),.45)
    serial=time.perf_counter_ns()-t
    if last: w.write(last)
    s0=ss(); t0=time.perf_counter_ns(); a=call(); t1=time.perf_counter_ns(); s1=ss()
    d=[(s1[k][0]-s0[k][0],s1[k][1]-s0[k][1],s1[k][2]-s0[k][2]) for k in s1 if k in s0]
    last=dict(kind='call',i=i,cond=c,serial_ns=serial,pre_ns=a-t0,fwd_ns=t1-a,total_ns=t1-t0,sched=[x for x in d if x[2]],wall_utc=time.time())
w.write(last); w.close()
