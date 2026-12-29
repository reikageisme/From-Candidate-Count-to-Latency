#!/data/data/com.termux/files/usr/bin/bash
# Phiên A36 (PREREG_RT_A36_20261230), chạy trong Termux: bash phien.sh <RUN_ID>. Không ghi đè.
H=$HOME/a36_trial; o=$H/$1; mkdir "$o" || exit 2; exec > "$o/phien.log" 2>&1
A="--attacks-dir $H/att/attacks_v8n320_img --attacks-index $H/att/attacks_v8n320_img/attacks_index_img.json --n-images 50 --repeats 5"
for s in "lon1 7 16001" "lon4 4,5,6,7 16002"; do set -- $s; sleep 90; date -u; bash "$H/repo/sponge-sim/studies/rt_a36/chay.sh" "$2" "$o/$1" $A --order-seed "$3"; echo "$1 rc=$?"; done
date -u; touch "$o/XONG"
