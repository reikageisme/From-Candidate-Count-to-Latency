A=/mnt/c/Data/rt_ryzen_backup_20261229; P=$A/code_at_tag/sponge-sim/studies/rt_deadline/analyze.py
for d in cores5/rt25 cores5/rt01 cores5/allocv8 cores4/rt25 cores4/rt01 cores1/allocv5; do n=${d/\//_}
 ( python3 -X utf8 $P $A/full-01_copy/full-01/$d/run $A/analysis/$n.json > $A/analysis/$n.txt 2>&1; echo "$n rc=$?" ) & done; wait
python3 -X utf8 $A/report_rt.py $A/analysis $A/analysis/report.md
