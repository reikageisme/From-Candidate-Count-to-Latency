"""Đưa máy về nhiệt độ và xung ổn định TRƯỚC khi bấm giờ: chạy tải trên đúng các lõi sẽ đo (SPONGE_PROFILES) trong <giây> giây. In benchmark tham chiếu mỗi 20 giây.
Lý do: ở a36-02 điểm tham chiếu đầu đo lúc máy chưa ở trạng thái ổn định nên cả 10/10 đợt bị cờ trôi."""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
cpus = json.loads(os.environ['SPONGE_PROFILES'])['P1_cpu2']
os.sched_setaffinity(0, set(cpus))
import torch
torch.set_num_threads(len(cpus))
from sponge_sim import timing
a, t0, nxt = torch.randn(512, 512), time.time(), 0
while (d := time.time() - t0) < float(sys.argv[1]):
    if d >= nxt:
        print(round(d), round(timing.reference_ms(), 4), flush=True)
        nxt += 20
    a = torch.tanh(a @ a)
