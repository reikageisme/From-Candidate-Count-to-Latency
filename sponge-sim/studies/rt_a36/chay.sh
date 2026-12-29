#!/data/data/com.termux/files/usr/bin/bash
# $1 = CPU, $2 = thư mục ra, còn lại = tham số của stream_a36.py
H=$HOME/a36_trial; c=$1; o=$2; shift 2
proot-distro login ubuntu --shared-tmp -- env SPONGE_REPO_ROOT=$H/repo YOLO_CONFIG_DIR=/tmp SPONGE_PROFILES="{\"P1_cpu2\":[$c]}" PYTHONDONTWRITEBYTECODE=1 MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736 bash -c "cd $H/repo/sponge-sim; exec $HOME/sponge-sim/venv/bin/python -X utf8 studies/rt_a36/stream_a36.py --run-dir $o $*" 2>&1 | grep -v "sanitize binding"
exit ${PIPESTATUS[0]}
