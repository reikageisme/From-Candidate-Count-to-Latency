#!/usr/bin/env bash
# Phiên xác nhận (PREREG_RT_CONFIRM_20261229). Gate, khóa xung và dồn ngắt theo rt_session.sh.
#   PREREG_TAG=<tag> RUN_ID=<id> bash sponge-sim/studies/rt_confirm/session.sh smoke|full
# Chạy từ bản clone ở đúng tag; .venv, outputs, yolov8n.pt là liên kết tới kho dữ liệu, nên manifest ghi đúng commit của mã đang chạy.
# Phần 1 (stream.py): mỗi mức lõi khóa một lần, 4 lượt; môi trường YÊN (ngắt dồn về CPU 0, timer dừng) hay THƯỜNG (ngắt USB / Wi-Fi / mạng dây ở CPU 1 / 2 / 3 như lúc khởi động, timer chạy): 5 lõi Y T T Y, 4 lõi T Y Y T.
# Phần 2 (alloc_procs.py): 1 lõi, môi trường yên, 18 tiến trình; D = glibc mặc định, F = cố định: DDF lặp 6 lần.
set -uo pipefail
mode="${1:?smoke|full}"; case "$mode" in smoke) sx=(--n-images 1 --repeats 1); ax=(--n-images 1 --repeats 1); seq="D F" ;; full) sx=(); ax=(); seq="D D F D D F D D F D D F D D F D D F" ;; *) exit 2 ;; esac
code="$(cd -- "$(dirname -- "$0")/../../.." && pwd)"; cd "$code"; repo="$code"; tag="${PREREG_TAG:?}"; root="$repo/runs/confirm/${RUN_ID:?}"
export SPONGE_REPO_ROOT="$repo" YOLO_CONFIG_DIR="$repo/.ultralytics" PYTHONDONTWRITEBYTECODE=1
py="$repo/.venv/bin/python"; lock="$code/sponge-sim/studies/linux_profile/lock_env_multi.py"; q="$code/sponge-sim/studies/rt_confirm"; att="$repo/runs/confirm/attacks_confirm"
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
for spec in "5 1,2,3,4,5 yen thuong thuong yen" "4 2,3,4,5 thuong yen yen thuong"; do
  read -r lv cpus e1 e2 e3 e4 <<< "$spec"; quiet; lockto "$cpus" || { say "KHÔNG khóa được cores$lv"; exit 3; }
  export SPONGE_PROFILES="{\"P1_cpu2\":[$cpus]}"; k=0
  for env in $e1 $e2 $e3 $e4; do
    k=$((k + 1)); out="$root/cores$lv/${k}_$env"; mkdir -p "$out"; if [ "$env" = yen ]; then quiet; else ordinary; place || { say "đặt ngắt lỗi"; exit 4; }; fi
    cat /proc/interrupts > "$out/interrupts_truoc.txt"; cat /proc/irq/[0-9]*/effective_affinity_list | sort | uniq -c > "$out/irq_effective.txt"
    settle "$env" || true; where "$env" > "$out/ngat_truoc.txt" || { say "ngắt sai chỗ trước cores$lv $k $env"; exit 4; }
    gate "$cpus" "$out/xung_truoc.log" || { say "gate trước lỗi cores$lv $k $env"; exit 4; }
    say "start stream cores$lv $k $env"
    (cd sponge-sim; "$py" -X utf8 "$q/stream.py" --run-dir "$out/run" --attacks-dir "$att" --attacks-index "$q/attacks_index_confirm.json" --order-seed $((14000 + lv * 10 + k)) "${sx[@]}" > "$out/run.log" 2>&1); rc=$?
    cat /proc/interrupts > "$out/interrupts_sau.txt"; where "$env" > "$out/ngat_sau.txt" || { say "ngắt sai chỗ sau cores$lv $k $env"; exit 4; }; gate "$cpus" "$out/xung_sau.log" || { say "gate sau lỗi cores$lv $k $env"; exit 4; }
    say "end stream cores$lv $k $env rc=$rc"; [ "$rc" = 0 ] || exit "$rc"; touch "$out/DONE"
  done
  unlock || exit 4
done
quiet; lockto 2 || exit 3; export SPONGE_PROFILES='{"P1_cpu2":[2]}'; mkdir -p "$root/alloc"; gate 2 "$root/alloc/xung_truoc.log" || exit 4; i=0
for g in $seq; do
  i=$((i + 1)); n=$(printf %02d $i); if [ "$g" = D ]; then pre=(env -u MALLOC_MMAP_THRESHOLD_ -u MALLOC_TRIM_THRESHOLD_); else pre=(env); fi
  (cd sponge-sim; "${pre[@]}" "$py" -X utf8 "$q/alloc_procs.py" --out "$root/alloc/p${n}_$g.jsonl" --order-seed $((15000 + i)) "${ax[@]}" > "$root/alloc/p${n}_$g.log" 2>&1); rc=$?; say "alloc $n $g rc=$rc"; [ "$rc" = 0 ] || exit "$rc"
done
gate 2 "$root/alloc/xung_sau.log" || exit 4; unlock || exit 4
say SESSION_DONE; touch "$root/ALL_DONE"
