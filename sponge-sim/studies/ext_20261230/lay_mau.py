"""Ghi xung và nhiệt độ mỗi 5 giây trong lúc đo (chạy ở lõi nhỏ CPU 0, ngoài các lõi đo). Chỉ đọc. Quá 75 °C CPU hoặc 43 °C pin thì tạo file NONG để script phiên dừng ở ranh giới thí nghiệm.
    python lay_mau.py <file ra .jsonl> <pid cần theo>"""
import json, os, re, sys, time
from pathlib import Path
os.sched_setaffinity(0, {0})
Z = [(p / 'temp', n) for p in Path('/sys/class/thermal').glob('thermal_zone*') if re.fullmatch(r'cpu-\d-\d|cpuss-\d|battery', n := (p / 'type').read_text().strip())]


def rd(p):
    try:
        return int(Path(p).read_text())
    except (OSError, ValueError):
        return None


with open(sys.argv[1], 'x') as f:
    while os.path.exists(f'/proc/{sys.argv[2]}'):
        t = {n: v / 1000 for p, n in Z if (v := rd(p))}
        f.write(json.dumps(dict(wall_utc=time.time(), khz={c: rd(f'/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq') for c in (0, 4, 5, 6, 7)}, temp=t)) + '\n')
        f.flush()
        if max((v for k, v in t.items() if k != 'battery'), default=0) >= 75 or t.get('battery', 0) >= 43:
            Path(sys.argv[1]).with_name('NONG').touch()
        time.sleep(5)
