#!/data/data/com.termux/files/usr/bin/bash
# Trong Termux: bash arm_chay.sh <CPU> <D|F glibc mặc định|cố định> <lệnh python ...>. Chạy trong Ubuntu proot với đúng phiên bản thư viện của Ryzen.
A=$HOME/arm_full; c=$1; g=$2; shift 2
m=(); [ "$g" = F ] && m=(MALLOC_MMAP_THRESHOLD_=33554432 MALLOC_TRIM_THRESHOLD_=68719476736)
proot-distro login ubuntu --shared-tmp -- env "${m[@]}" SPONGE_REPO_ROOT=$A/repo YOLO_CONFIG_DIR=/tmp SPONGE_PROFILES="{\"P1_cpu2\":[$c]}" PYTHONDONTWRITEBYTECODE=1 bash -c "cd $A/repo/sponge-sim; exec $A/venv/bin/python -X utf8 $*" 2>&1 | grep -v "sanitize binding"
exit ${PIPESTATUS[0]}
