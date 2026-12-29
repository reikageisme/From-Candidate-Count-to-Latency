#!/usr/bin/env bash
# Dựng máy đo Ryzen từ USB Xubuntu live mới (29/12/2026). Chạy bằng người dùng thường (có sudo), cần mạng, sau live_usb_setup_ssh.sh.
# Chạy lại được: phần đã xong được bỏ qua. Sau khi KHỞI ĐỘNG LẠI máy đo phải chạy lại vì đầu vào nằm trong RAM.
set -euo pipefail
stop() { echo "DỪNG: $*" >&2; exit 1; }
want=0eb43f79a9e58c91be1c419c8604cc184834b5c720ac8a14fc521357b5b9c17b; data=/mnt/d/Sponge-patch-study/transfer
grep -q "Ryzen 5 5500" /proc/cpuinfo || stop "đây không phải máy đo Ryzen 5 5500"
[ "$(id -u)" != 0 ] || stop "đừng chạy bằng sudo"
# SỬA 29/12/2026 (chạy thật lần 1): tắt bộ tự cập nhật TRƯỚC khi cài, không phải ở cuối (28/11 nó đã làm đầy USB giữa phiên đo).
sudo systemctl stop apt-daily.timer apt-daily-upgrade.timer motd-news.timer man-db.timer fstrim.timer 2> /dev/null || true
retry() { local i; for i in 1 2 3 4 5; do "$@" && return 0; echo "thử lại lần $i: $1 $2" >&2; sleep 10; done; return 1; }
echo "== Gói hệ thống"; need=(); for p in git python3-venv python3-psutil libgl1 "linux-tools-$(uname -r)"; do dpkg -s "$p" > /dev/null 2>&1 || need+=("$p"); done
[ ${#need[@]} -eq 0 ] || { sudo apt-get update && sudo apt-get install -y --no-install-recommends "${need[@]}" && sudo apt-get clean; }
echo "== Ổ dữ liệu của Windows (chỉ đọc)"
sudo mkdir -p /mnt/d
if ! mountpoint -q /mnt/d; then
  for part in $(lsblk -nrpo NAME,FSTYPE | awk '$2=="ntfs"{print $1}'); do
    sudo mount -o ro "$part" /mnt/d 2> /dev/null || continue
    [ -f "$data/inputs_rt_20261229.tar" ] && break
    sudo umount /mnt/d
  done
fi
[ -f "$data/inputs_rt_20261229.tar" ] || stop "không thấy ổ D của Windows. Tắt Windows bằng Shift + Shut down rồi thử lại"
echo "== Mã"
mkdir -p ~/ws && cd ~/ws
# SỬA: --filter=blob:none để chỉ tải các file sẽ checkout. Bản cũ tải mọi blob (kết quả cũ, hình) rồi đứt mạng "early EOF".
[ -d repo_rt ] || retry git clone --filter=blob:none --single-branch --branch amd-replication-20261124 --depth 1 --no-checkout https://github.com/reikageisme/From-Candidate-Count-to-Latency.git repo_rt
cd repo_rt
if [ -z "$(git ls-files | head -1)" ]; then   # bỏ kết quả cũ và hình để tiết kiệm chỗ trên USB
  git sparse-checkout set --no-cone '/*' '!/sponge-sim/results/' '!/paper_en/cac_ban/' '!/figures/' '!/ket_qua/'
  retry git checkout -q amd-replication-20261124
fi
if ! git merge-base --is-ancestor "$(git ls-remote "$data/rt_code_20261229.bundle" refs/heads/amd-replication-20261124 | cut -f1)" HEAD 2> /dev/null; then
  git fetch -q "$data/rt_code_20261229.bundle" amd-replication-20261124 && git merge -q --ff-only FETCH_HEAD
fi
git log --oneline -1
echo "== Thư viện (khoảng 1,7 GB)"
req=sponge-sim/studies/linux_profile/requirements_pi5.txt
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -c 'import torch, torchvision, ultralytics, cv2, scipy, psutil' 2> /dev/null ||
  {  # SỬA: tải wheel vào RAM (có thử lại, file đã tải được dùng lại), rồi cài ngoại tuyến; mạng đứt không phải làm lại từ đầu
    mkdir -p /dev/shm/whl
    retry .venv/bin/pip download --no-cache-dir --retries 10 --timeout 60 -d /dev/shm/whl --extra-index-url https://download.pytorch.org/whl/cpu -r "$req"
    .venv/bin/pip install --no-cache-dir --no-index --find-links /dev/shm/whl -r "$req"
    rm -rf /dev/shm/whl
  }
.venv/bin/python -c 'import torch, torchvision, ultralytics as u; v=(torch.__version__, torchvision.__version__, u.__version__); print(v); assert v==("2.13.0+cpu","0.28.0+cpu","8.4.90")'
echo "== Đầu vào (trong RAM)"
if [ ! -f /dev/shm/in/INPUTS_SHA256.txt ]; then
  echo "$want  $data/inputs_rt_20261229.tar" | sha256sum -c --quiet || stop "gói đầu vào hỏng"
  mkdir -p /dev/shm/in && tar -xf "$data/inputs_rt_20261229.tar" -C /dev/shm/in
fi
(cd /dev/shm/in && sha256sum -c --quiet INPUTS_SHA256.txt) || stop "đầu vào không khớp SHA-256"
ln -sfn /dev/shm/in/outputs outputs; ln -sfn /dev/shm/in/yolov8n.pt yolov8n.pt; mkdir -p .ultralytics runs/rt
cd /; sudo umount /mnt/d
sudo systemctl stop apt-daily.timer apt-daily-upgrade.timer motd-news.timer man-db.timer fstrim.timer 2> /dev/null || true
echo "== Kiểm"; sudo -n turbostat --quiet --show Busy%,Bzy_MHz --interval 1 --num_iterations 1 > /dev/null && echo "turbostat chạy được"
[ -z "$(swapon --noheadings)" ] && echo "không có swap" || echo "CHÚ Ý: swap đang bật"
cd ~/ws/repo_rt/sponge-sim && ../.venv/bin/python -X utf8 tests/e2e_rt_deadline.py
df -h / /dev/shm; echo "MÁY ĐO SẴN SÀNG"
