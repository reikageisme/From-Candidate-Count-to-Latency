#!/usr/bin/env bash
# Bản đầy đủ của chẩn đoán đánh thức luồng (KE_HOACH_CHAN_DOAN.md). Không ghi đè.
set -uo pipefail
export REPO=$HOME/ws/repo_rt; cd $REPO; py=$REPO/.venv/bin/python; lock=$REPO/sponge-sim/studies/linux_profile/lock_env_multi.py; o=$HOME/ws/diag/$1; n=$2; [ ! -e $o ] || exit 2; mkdir -p $o; exec >> $o/diag.log 2>&1
export YOLO_CONFIG_DIR=$REPO/.ultralytics MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736; T=(fwupd-refresh.timer anacron.timer sysstat-collect.timer sysstat-summary.timer); S=(); CUR=
for t in "${T[@]}"; do systemctl is-active --quiet $t && sudo -n systemctl stop $t && S+=($t); done
for f in /proc/irq/[0-9]*/smp_affinity_list; do echo "$f $(cat $f)"; done > $o/irq_goc.txt
while read -r f a; do echo 0 | sudo -n tee $f > /dev/null 2>&1; done < $o/irq_goc.txt
fin() { [ -n "$CUR" ] && sudo -n $py $lock unlock $CUR; while read -r f a; do echo $a | sudo -n tee $f > /dev/null 2>&1; done < $o/irq_goc.txt; for t in "${S[@]}"; do sudo -n systemctl start $t; done; date -u; touch $o/HET; }
trap fin EXIT
for c in 2,3,4,5 1,2,3,4,5; do
  L=$(echo $c | tr ',' '\n' | wc -l); CUR=$c; sudo -n $py $lock lock $c 3600000 --seconds 35 || { sleep 5; sudo -n $py $lock lock $c 3600000 --seconds 35; } || exit 3
  export SPONGE_PROFILES="{\"P1_cpu2\":[$c]}"; k=0
  for p in macdinh ACTIVE ACTIVE macdinh; do k=$((k+1)); date -u; if [ $p = ACTIVE ]; then OMP_WAIT_POLICY=ACTIVE $py -X utf8 $HOME/ws/diag/diag_wake.py $o/cores${L}_${k}_$p.jsonl $n; else $py -X utf8 $HOME/ws/diag/diag_wake.py $o/cores${L}_${k}_$p.jsonl $n; fi; echo "cores$L khoi$k $p rc=$?"; done
  sudo -n $py $lock unlock $c; CUR=
done
