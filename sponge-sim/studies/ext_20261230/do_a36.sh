#!/data/data/com.termux/files/usr/bin/bash
# Người dùng tự gõ trên điện thoại khi đã cắm sạc và để yên máy: bash ~/do.sh
# Chạy phiên a36-full-02: gọi nguyên arm_phien.sh cho TỪNG bước, giữa hai bước ghi trạng thái sạc (không ghi trong lúc đo). Gõ lại lệnh này sẽ chạy tiếp các bước chưa xong.
ID=${1:-a36-full-02}; MODE=${2:-full}; CHO=${3:-180}; shift 3 2>/dev/null
BUOC=${*:-aa320 e1 e1nc1l e9mc_1 e10c seq_1 paced_1 al_D01 al_D02 al_F01 al_D03 al_D04 al_F02 al_D05 al_D06 al_F03 seq_2 e9mc_4 e10c_4}
A=$HOME/arm_full; R=$A/runs/$ID; P=$A/repo/sponge-sim/studies/ext_20261230/arm_phien.sh
if [ "$TRONG" != 1 ]; then
  pgrep -f "arm_phien.sh" >/dev/null && { echo "Dang do roi, khong can go lai."; exit 0; }
  timeout 15 termux-battery-status | grep -q '"plugged": "PLUGGED' || { echo "CHUA CAM SAC - cam sac roi go lai."; exit 1; }
  mkdir -p "$R"; termux-wake-lock; pgrep -x sshd >/dev/null || sshd
  TRONG=1 setsid nohup bash "$0" "$ID" "$MODE" "$CHO" $BUOC > "$R/gac.log" 2>&1 < /dev/null &
  echo "DA BAT DAU. Trong 3 phut: tat man hinh, de yen, giu sac. Dung bam Exit o Termux."; exit 0
fi
ghi() { echo "{\"luc\":\"$(date -u +%FT%TZ)\",\"truoc\":\"$1\",\"pin\":$(timeout 15 termux-battery-status | tr -d '\n ' || true)}" >> "$R/pin.jsonl"; }
sleep "$CHO"
for b in $BUOC; do ghi "$b"; bash "$P" "$ID" "$MODE" "$b"; rm -f "$R/HET"; done
ghi het; touch "$R/HET_PHIEN"
