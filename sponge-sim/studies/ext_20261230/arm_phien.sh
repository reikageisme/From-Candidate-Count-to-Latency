#!/data/data/com.termux/files/usr/bin/bash
# Phiên ARM trên Galaxy A36: bash arm_phien.sh <RUN_ID> <smoke|full> <bước ...>. Mỗi bước: nghỉ, làm ấm trên đúng lõi đo, đo, SHA-256. Không ghi đè; bước lỗi thì ghi rồi chạy tiếp bước sau.
A=$HOME/arm_full; R=$A/runs/$1; mode=$2; shift 2; S=$A/repo/sponge-sim/studies; X=$S/ext_20261230; mkdir -p "$R"; log=$R/session.log
say() { echo "[$(date -u +%FT%TZ)] $*" >> "$log"; }
termux-wake-lock 2>/dev/null
if [ "$mode" = smoke ]; then nghi=2; am=10; sm=--smoke; n10="--n-images 1 --repeats 1"; na="--n-images 1 --repeats 1"; ns="--n-images 1 --repeats 1"; np="--n-images 6 --rounds 1"
else nghi=60; am=180; sm=; n10="--n-images 20 --repeats 6"; na="--n-images 2 --repeats 4"; ns="--n-images 200 --repeats 5"; np="--n-images 200 --rounds 8"; fi
T=$(cat "$A/period_ms.txt" 2>/dev/null); att="--attacks-dir $A/att/attacks_confirm --attacks-index $S/rt_confirm/attacks_index_confirm.json"; bk="--backends torch_pure tv_nms"
for b in "$@"; do
  o=$R/$b; [ -e "$o/DONE" ] && continue; [ -e "$o" ] && mv "$o" "$o.hong-$(date -u +%Y%m%dT%H%M%SZ)"; mkdir -p "$o"; c=7; g=F; r="--run-dir $o/run"
  case $b in
    aa320)   k="$S/e5_protocol/run.py $r --profiles P1_cpu2 $sm" ;;
    e1)      g=D; k="$S/e1_dose/run.py $r --profiles P1_cpu2 $sm" ;;
    e1nc1l)  g=D; k="$S/e1_dose/run.py $r --profiles P1_cpu2 --nc1-large $sm" ;;
    e9mc_1)  k="$S/multicore/e9_reduced.py $r $sm" ;;
    e9mc_4)  c=4,5,6,7; k="$S/multicore/e9_reduced.py $r $sm" ;;
    e10c)    k="$X/alloc_e10r.py $r --order-seed 10202 $n10" ;;
    e10c_4)  c=4,5,6,7; k="$X/alloc_e10r.py $r --order-seed 10202 $n10" ;;
    al_D*)   g=D; k="$X/alloc_e10r.py $r --order-seed $((17000 + ${b#al_D})) $na" ;;
    al_F*)   k="$X/alloc_e10r.py $r --order-seed $((17000 + ${b#al_F})) $na" ;;
    seq_*)   c=$(cat "$A/cpus_ort.txt"); k="$X/stream_ext.py $r --mode seq --model v8n_ort --onnx $A/yolov8n_320.onnx $att $bk $ns --order-seed 1810${b#seq_}" ;;
    paced_*) c=$(cat "$A/cpus_ort.txt"); k="$X/stream_ext.py $r --mode paced --period-ms $T --model v8n_ort --onnx $A/yolov8n_320.onnx $att $bk $np --order-seed 1820${b#paced_}" ;;
    *) say "không có bước $b"; continue ;;
  esac
  sleep $nghi; bash "$X/arm_chay.sh" $c $g "$X/am_may.py $am" > "$o/am_may.log" 2>&1
  python3 "$X/lay_mau.py" "$o/mau.jsonl" $$ > "$o/mau.err" 2>&1 & m=$!
  say "bat dau $b cpu=$c glibc=$g"; echo "$k" > "$o/lenh.txt"
  bash "$X/arm_chay.sh" $c $g "$k" > "$o/run.log" 2>&1; rc=$?; kill $m 2>/dev/null; wait $m 2>/dev/null
  say "xong $b rc=$rc"; [ $rc = 0 ] && { (cd "$o" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS); touch "$o/DONE"; }
  [ -e "$o/NONG" ] && { say "may nong o $b, nghi 10 phut"; sleep 600; }
done
say HET; touch "$R/HET"
