#!/usr/bin/env bash
# Phiên thời hạn thực trên máy AMD (PREREG_RT_RYZEN). Viết 29/12/2026. Gộp cách làm của multicore_session.sh và run_multicore_v2.sh (hai file đó giữ nguyên).
#   PREREG_TAG=<tag> RUN_ID=<id> bash sponge-sim/studies/linux_profile/rt_session.sh smoke|full [mức ...]     (mặc định: 5 4 1)
# Mức 5, 4: aa320 rt25 rt01, riêng mức 5 thêm allocv8. Mức 1: allocv5. Mỗi mức một phiên khóa xung riêng; dừng ở lỗi đầu tiên, luôn mở khóa.
# Biến glibc: cố định (như E10-C) cho aa320/rt25/rt01; MẶC ĐỊNH (không đặt) cho allocv8/allocv5 vì đó là điều cần kiểm.
set -uo pipefail
mode="${1:?smoke|full}"; shift || true
case "$mode" in smoke) extra=(--smoke) ;; full) extra=() ;; *) echo "smoke|full" >&2; exit 2 ;; esac
levels=("$@"); [ ${#levels[@]} -eq 0 ] && levels=(5 4 1)
repo="$(cd -- "$(dirname -- "$0")/../../.." && pwd)"; cd "$repo"
tag="${PREREG_TAG:?đặt PREREG_TAG}"; root="$repo/runs/rt/${RUN_ID:?đặt RUN_ID}"
py="$repo/.venv/bin/python"; lock="$repo/sponge-sim/studies/linux_profile/lock_env_multi.py"; attacks="$repo/runs/rt/attacks_v8n320"; img="$repo/runs/rt/attacks_v8n320_img"
[ "$(git rev-parse HEAD)" = "$(git rev-parse "$tag^{commit}")" ] && git diff --quiet HEAD -- sponge-sim || { echo "HEAD khác tag hoặc cây bẩn" >&2; exit 2; }
mkdir -p "$root"; log="$root/session.log"; say() { echo "[$(date -u +%FT%TZ)] $*" >> "$log"; }

# Giảm nhiễu nền, thêm 29/12/2026 trước tag (khác phiên 04/12, khai trong PREREG): dừng các timer còn chạy, chặn ngủ, dồn ngắt phần cứng về CPU 0.
# Trên USB mới, ngắt của USB / Wi-Fi / mạng dây nằm ở CPU 1 / 2 / 3, tức đúng các lõi đo. Ngắt do kernel quản lý (nvme) không dời được: bỏ qua, có ghi lại.
timers=(fwupd-refresh.timer anacron.timer sysstat-collect.timer sysstat-summary.timer motd-news.timer man-db.timer fstrim.timer); stopped=()
irqs() { local f; for f in /proc/irq/[0-9]*/"$1"; do echo "$(basename "$(dirname "$f")") $(cat "$f" 2> /dev/null)"; done; }
quiet() {
  local t i a
  for t in "${timers[@]}"; do systemctl is-active --quiet "$t" && sudo -n systemctl stop "$t" && stopped+=("$t"); done
  sudo -n systemctl mask --runtime sleep.target suspend.target hibernate.target > /dev/null 2>&1
  cat /proc/interrupts > "$root/interrupts_truoc.txt"; irqs smp_affinity_list > "$root/irq_goc.txt"
  while read -r i a; do echo 0 | sudo -n tee "/proc/irq/$i/smp_affinity_list" > /dev/null 2>&1 || true; done < "$root/irq_goc.txt"
  irqs effective_affinity_list > "$root/irq_khi_do.txt"; say "đã dừng timer: ${stopped[*]:-không có}; ngắt dồn về CPU 0 (xem irq_khi_do.txt)"
}
unquiet() {
  local t i a
  cat /proc/interrupts > "$root/interrupts_sau.txt"
  while read -r i a; do [ -n "$a" ] && echo "$a" | sudo -n tee "/proc/irq/$i/smp_affinity_list" > /dev/null 2>&1 || true; done < "$root/irq_goc.txt"
  sudo -n systemctl unmask --runtime sleep.target suspend.target hibernate.target > /dev/null 2>&1
  for t in ${stopped[@]+"${stopped[@]}"}; do sudo -n systemctl start "$t" || true; done
  say "đã trả lại ngắt và timer"
}
warm() { sudo -n turbostat --quiet --show Busy% --interval 1 --num_iterations 1 > /dev/null 2>&1 || true; }

gate() {  # $1 = danh sách CPU, $2 = file ghi xung
  local c
  for c in ${1//,/ }; do [ "$(cat "/sys/devices/system/cpu/cpu$((c + 6))/online")" = 0 ] || return 1; done
  [ "$(cat /sys/devices/system/cpu/cpufreq/boost)" = 0 ] && [ "$(swapon --noheadings | wc -l)" = 0 ] || return 1
  ! systemctl is-active --quiet apt-daily.timer && ! systemctl is-active --quiet apt-daily-upgrade.timer || return 1
  [ "$(df --output=avail -m "$root" | tail -1)" -ge 500 ] || return 1   # như phiên 04/12; cả phiên sinh khoảng 200 MB (bản đầu ghi 1500, sẽ tự chặn giữa phiên trên USB 4 GB)
  warm; sudo -n "$py" "$lock" verify "$1" --seconds 10 > "$2"
}

one() (  # $1 = mức, $2 = CPU, $3 = thí nghiệm. Chạy trong shell con để biến glibc không lan sang thí nghiệm khác.
  set -e
  out="$root/cores$1/$3"; [ ! -e "$out" ]; mkdir -p "$out"
  export SPONGE_PROFILES="{\"P1_cpu2\":[$2]}" YOLO_CONFIG_DIR="$repo/.ultralytics"
  unset MALLOC_MMAP_THRESHOLD_ MALLOC_TRIM_THRESHOLD_
  case "$3" in alloc*) ;; *) export MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736 ;; esac
  "$py" -m pip freeze > "$out/environment.txt"; git rev-parse HEAD > "$out/prereg_commit.txt"; lscpu > "$out/lscpu.txt"; getconf PAGESIZE > "$out/pagesize.txt"
  cd sponge-sim; rt=(studies/rt_deadline/run.py --run-dir "$out/run" "${extra[@]}")
  case "$3" in
    aa320)   cmd=(studies/e5_protocol/run.py --run-dir "$out/run" --profiles P1_cpu2 "${extra[@]}") ;;
    rt25)    cmd=("${rt[@]}" --model v8n320 --attacks-dir "$attacks" --img-attacks-dir "$img" --tau 0.25 --repeats 20) ;;
    rt01)    cmd=("${rt[@]}" --model v8n320 --attacks-dir "$attacks" --img-attacks-dir "$img" --tau 0.01 --repeats 10) ;;
    allocv8) cmd=("${rt[@]}" --model v8n320 --attacks-dir "$attacks" --tau 0.25 --repeats 20 --no-cap-only --alloc-arms) ;;
    allocv5) cmd=("${rt[@]}" --model v5s640 --tau 0.25 --repeats 20 --no-cap-only --alloc-arms --backends tv_nms) ;;
    *) exit 2 ;;
  esac
  gate "$2" "$out/xung_truoc.log"
  "$py" -X utf8 "${cmd[@]}" > "$out/run.log" 2>&1
  gate "$2" "$out/xung_sau.log"
  touch "$out/DONE"
)

quiet; trap unquiet EXIT
for level in "${levels[@]}"; do
  case "$level" in 1) cpus=2; exps=(allocv5) ;; 4) cpus=2,3,4,5; exps=(aa320 rt25 rt01) ;; 5) cpus=1,2,3,4,5; exps=(aa320 rt25 rt01 allocv8) ;; *) echo "mức 1|4|5" >&2; exit 2 ;; esac
  warm; ok=0
  for try in 1 2; do sudo -n "$py" "$lock" lock "$cpus" 3600000 --seconds 35 >> "$log" 2>&1 && { ok=1; break; }; say "khóa cores$level lỗi lần $try"; sleep 5; warm; done
  [ "$ok" = 1 ] || { say "KHÔNG khóa được cores$level"; exit 3; }
  rc=0
  for e in "${exps[@]}"; do say "start $e cores$level $mode"; one "$level" "$cpus" "$e" >> "$log" 2>&1; rc=$?; say "end $e cores$level rc=$rc"; [ "$rc" = 0 ] || break; done
  sudo -n "$py" "$lock" unlock "$cpus" >> "$log" 2>&1 || { say "mở khóa lỗi"; rc=4; }
  [ "$rc" = 0 ] || exit "$rc"
done
say SESSION_DONE; touch "$root/ALL_DONE"
