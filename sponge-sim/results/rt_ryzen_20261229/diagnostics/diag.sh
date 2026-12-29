#!/usr/bin/env bash
# Chẩn đoán khám phá sau phiên chính. Cùng cách khóa xung và dồn ngắt như rt_session.sh; ghi vào ~/ws/diag/<id>.
set -uo pipefail
export REPO=$HOME/ws/repo_rt; cd $REPO; py=$REPO/.venv/bin/python; lock=$REPO/sponge-sim/studies/linux_profile/lock_env_multi.py; o=$HOME/ws/diag/$1; n=$2; mkdir -p $o; log=$o/diag.log; exec >> $log 2>&1
export YOLO_CONFIG_DIR=$REPO/.ultralytics; T=(fwupd-refresh.timer anacron.timer sysstat-collect.timer sysstat-summary.timer); S=()
for t in "${T[@]}"; do systemctl is-active --quiet $t && sudo -n systemctl stop $t && S+=($t); done
for f in /proc/irq/[0-9]*/smp_affinity_list; do echo "$f $(cat $f)"; done > $o/irq_goc.txt
while read -r f a; do echo 0 | sudo -n tee $f > /dev/null 2>&1; done < $o/irq_goc.txt
fin() { sudo -n $py $lock unlock ${CUR:-2,3,4,5}; while read -r f a; do echo $a | sudo -n tee $f > /dev/null 2>&1; done < $o/irq_goc.txt; for t in "${S[@]}"; do sudo -n systemctl start $t; done; date -u; touch $o/HET; }
trap fin EXIT
date -u; CUR=2,3,4,5; sudo -n $py $lock lock $CUR 3600000 --seconds 35 || { sleep 5; sudo -n $py $lock lock $CUR 3600000 --seconds 35; } || exit 3
export SPONGE_PROFILES='{"P1_cpu2":[2,3,4,5]}' MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736
$py -X utf8 $o/../diag_wake.py $o/wake_macdinh.jsonl $n; echo "rc=$?"; OMP_WAIT_POLICY=ACTIVE $py -X utf8 $o/../diag_wake.py $o/wake_active.jsonl $n; echo "rc=$?"
sudo -n $py $lock unlock $CUR; CUR=2; sudo -n $py $lock lock $CUR 3600000 --seconds 35 || exit 3
unset MALLOC_MMAP_THRESHOLD_ MALLOC_TRIM_THRESHOLD_; export SPONGE_PROFILES='{"P1_cpu2":[2]}'
$py -X utf8 $o/../diag_gap.py $o/gap.jsonl; echo "rc=$?"
