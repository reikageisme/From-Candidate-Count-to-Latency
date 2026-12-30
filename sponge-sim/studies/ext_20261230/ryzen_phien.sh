#!/usr/bin/env bash
# Phiên mở rộng trên Ryzen (PREREG_EXT_20261230). Khóa xung, dồn ngắt, cổng kiểm: chép nguyên từ rt_confirm/session.sh, chỉ dùng môi trường YÊN.
#   PREREG_TAG=<tag> RUN_ID=<id> bash sponge-sim/studies/ext_20261230/ryzen_phien.sh smoke|full <bước ...>
# Bước: v5s_1 v5s_2 (thời hạn, YOLOv5s 320 px, 5 lõi) | p8_5 p8_4 p5_5 p5_5_15 (camera giả lập: YOLOv8n 5 / 4 lõi, YOLOv5s 5 lõi ở 30 và 15 FPS) | al_D<nn> al_F<nn> al_G<nn> (cấp phát, 1 lõi; G = mặc định, đúng thứ tự nhánh 28/11)
set -uo pipefail
mode="${1:?smoke|full}"; shift; case "$mode" in smoke) ss=(--n-images 1 --repeats 1); ps=(--n-images 6 --rounds 1); as=(--n-images 1 --repeats 1) ;; full) ss=(); ps=(); as=() ;; *) exit 2 ;; esac
code="$(cd -- "$(dirname -- "$0")/../../.." && pwd)"; cd "$code"; repo="$code"; tag="${PREREG_TAG:?}"; root="$repo/runs/ext/${RUN_ID:?}"
export SPONGE_REPO_ROOT="$repo" YOLO_CONFIG_DIR="$repo/.ultralytics" PYTHONDONTWRITEBYTECODE=1
py="$repo/.venv/bin/python"; lock="$code/sponge-sim/studies/linux_profile/lock_env_multi.py"; q="$code/sponge-sim/studies/ext_20261230"; c0="$code/sponge-sim/studies/rt_confirm"
[ "$(git rev-parse HEAD)" = "$(git rev-parse "$tag^{commit}")" ] && git diff --quiet HEAD -- sponge-sim || { echo "HEAD khác tag hoặc cây bẩn" >&2; exit 2; }
[ ! -e "$root" ] || { echo "RUN_ID đã có" >&2; exit 2; }
mkdir -p "$root"; log="$root/session.log"; say() { echo "[$(date -u +%FT%TZ)] $*" >> "$log"; }
timers=(fwupd-refresh.timer anacron.timer sysstat-collect.timer sysstat-summary.timer motd-news.timer man-db.timer fstrim.timer); stopped=(); cur=""
for f in /proc/irq/[0-9]*/smp_affinity_list; do echo "$f $(cat "$f")"; done > "$root/irq_goc.txt"
irq_back() { local f a; while read -r f a; do [ -n "$a" ] && echo "$a" | sudo -n tee "$f" > /dev/null 2>&1 || true; done < "$root/irq_goc.txt"; }
quiet() { local t f a; for t in "${timers[@]}"; do systemctl is-active --quiet "$t" && sudo -n systemctl stop "$t" && stopped+=("$t"); done
  while read -r f a; do echo 0 | sudo -n tee "$f" > /dev/null 2>&1 || true; done < "$root/irq_goc.txt"; }
# Trả mặt nạ gốc KHÔNG làm ngắt rời CPU 0 (thấy ở smoke-1), nên môi trường THƯỜNG đặt lại đúng lõi mà kernel đã chọn khi máy khởi động (đếm trong full-01/interrupts_truoc.txt).
dev=("39 xhci_hcd 1" "90 rtw88_pci 2" "64 enp8s0 3")                                    # số ngắt, thiết bị, lõi lúc khởi động: USB hệ thống, Wi-Fi, mạng dây
place() { local s i n c; for s in "${dev[@]}"; do read -r i n c <<< "$s"; [ -d "/proc/irq/$i/$n" ] || return 1; echo "$c" | sudo -n tee "/proc/irq/$i/smp_affinity_list" > /dev/null || return 1; done; }
where() { local s i n c; for s in "${dev[@]}"; do read -r i n c <<< "$s"; [ "$1" = yen ] && c=0; echo "$i $n cần $c đang $(cat "/proc/irq/$i/effective_affinity_list")"; [ "$(cat "/proc/irq/$i/effective_affinity_list")" = "$c" ] || return 1; done; }
# Kernel chỉ dời ngắt khi thiết bị phát ngắt kế tiếp: gợi mỗi thiết bị hoạt động rồi chờ, tối đa 90 giây, TRƯỚC khi bấm giờ.
settle() { local j; for j in $(seq 45); do where "$1" > /dev/null && return 0; sync; for d in enp8s0 wlp7s0; do ping -c 1 -W 1 -I "$d" 224.0.0.1 > /dev/null 2>&1 || true; done; sleep 1; done; return 1; }
ordinary() { local t; irq_back; for t in ${stopped[@]+"${stopped[@]}"}; do sudo -n systemctl start "$t" || true; done; stopped=(); }
fin() { [ -n "$cur" ] && { sudo -n "$py" "$lock" unlock "$cur" >> "$log" 2>&1 || say "mở khóa lỗi"; }; ordinary; sudo -n systemctl unmask --runtime sleep.target suspend.target hibernate.target > /dev/null 2>&1; say "đã trả lại máy"; }
trap fin EXIT
sudo -n systemctl mask --runtime sleep.target suspend.target hibernate.target > /dev/null 2>&1
warm() { sudo -n turbostat --quiet --show Busy% --interval 1 --num_iterations 1 > /dev/null 2>&1 || true; }
gate() { local c; for c in ${1//,/ }; do [ "$(cat "/sys/devices/system/cpu/cpu$((c + 6))/online")" = 0 ] || return 1; done
  [ "$(cat /sys/devices/system/cpu/cpufreq/boost)" = 0 ] && [ "$(swapon --noheadings | wc -l)" = 0 ] || return 1
  ! systemctl is-active --quiet apt-daily.timer && ! systemctl is-active --quiet apt-daily-upgrade.timer || return 1
  [ "$(df --output=avail -m "$root" | tail -1)" -ge 400 ] || return 1
  warm; sudo -n "$py" "$lock" verify "$1" --seconds 10 > "$2"; }
lockto() { local t; warm; for t in 1 2; do sudo -n "$py" "$lock" lock "$1" 3600000 --seconds 35 >> "$log" 2>&1 && { cur="$1"; return 0; }; say "khóa $1 lỗi lần $t"; sleep 5; warm; done; return 1; }
unlock() { sudo -n "$py" "$lock" unlock "$cur" >> "$log" 2>&1 && cur=""; }
"$py" -m pip freeze > "$root/environment.txt"; git rev-parse HEAD > "$root/prereg_commit.txt"; lscpu > "$root/lscpu.txt"
export MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736
steps=("$@"); quiet
att8=(--attacks-dir "$repo/runs/confirm/attacks_confirm" --attacks-index "$c0/attacks_index_confirm.json"); att5=(--attacks-dir "$repo/runs/ext/attacks_v5s320" --attacks-index "$q/attacks_index_v5s320.json")
for b in "${steps[@]}"; do
  out="$root/$b"; mkdir "$out" || exit 2; pre=(env)
  case "$b" in
    v5s_*) cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode seq --model v5s320 "${att5[@]}" --order-seed "1910${b#v5s_}" ${ss[@]+"${ss[@]}"}) ;;
    cap5_*) cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode seq --model v8n "${att8[@]}" --conds torch_pure:150 torch_pure:166 torch_pure:176 torch_pure:190 tv_nms:1626 --order-seed "1955${b#cap5_}" ${ss[@]+"${ss[@]}"}) ;;
    cap4_*) cpus=2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode seq --model v8n "${att8[@]}" --conds torch_pure:130 torch_pure:142 torch_pure:156 torch_pure:168 tv_nms:1498 --order-seed "1954${b#cap4_}" ${ss[@]+"${ss[@]}"}) ;;
    capv5_*) cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode seq --model v5s320 "${att5[@]}" --conds tv_nms:807 tv_nms:2000 --order-seed "1956${b#capv5_}" ${ss[@]+"${ss[@]}"}) ;;
    p8_5)  cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode paced --model v8n "${att8[@]}" --order-seed 19205 ${ps[@]+"${ps[@]}"}) ;;
    p8_4)  cpus=2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode paced --model v8n "${att8[@]}" --order-seed 19204 ${ps[@]+"${ps[@]}"}) ;;
    p5_5)  cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode paced --model v5s320 "${att5[@]}" --order-seed 19305 ${ps[@]+"${ps[@]}"}) ;;
    p5_5_15) cpus=1,2,3,4,5; cmd=("$q/stream_ext.py" --run-dir "$out/run" --mode paced --model v5s320 --period-ms 66.66666666666667 "${att5[@]}" --order-seed 19315 ${ps[@]+"${ps[@]}"}) ;;
    al_[DFG]*) cpus=2; n=$((10#${b:4})); f=$(((n * 3) % 48)); sd=$((19400 + n)); case "$b" in al_G*) f=0; sd=10202 ;; esac
           case "$b" in al_F*) ;; *) pre=(env -u MALLOC_MMAP_THRESHOLD_ -u MALLOC_TRIM_THRESHOLD_) ;; esac
           cmd=("$q/alloc_e10r.py" --run-dir "$out/run" --order-seed "$sd" --first "$f" ${as[@]+"${as[@]}"}) ;;
    *) say "không có bước $b"; exit 2 ;;
  esac
  [ "$cur" = "$cpus" ] || { [ -z "$cur" ] || unlock || exit 4; lockto "$cpus" || { say "KHÔNG khóa được $cpus"; exit 3; }; }
  export SPONGE_PROFILES="{\"P1_cpu2\":[$cpus]}"
  settle yen || true; where yen > "$out/ngat_truoc.txt" || { say "ngắt sai chỗ $b"; exit 4; }
  cat /proc/interrupts > "$out/interrupts_truoc.txt"; gate "$cpus" "$out/xung_truoc.log" || { say "gate trước lỗi $b"; exit 4; }
  say "start $b"; (cd sponge-sim; "${pre[@]}" "$py" -X utf8 "${cmd[@]}" > "$out/run.log" 2>&1 < /dev/null); rc=$?
  cat /proc/interrupts > "$out/interrupts_sau.txt"; gate "$cpus" "$out/xung_sau.log" || { say "gate sau lỗi $b"; exit 4; }
  say "end $b rc=$rc"; [ "$rc" = 0 ] || exit "$rc"; touch "$out/DONE"
done
unlock || exit 4
say SESSION_DONE; touch "$root/ALL_DONE"
