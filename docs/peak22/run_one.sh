#!/bin/bash
# run_one.sh ARM SEED: one Skopje Lite 2.2x peak run (cars reroute every 300 s), with guards.
# Done marker: out/peak22/ARM/sSEED/done (only on rc 0). No marker = never ran, cut off or crashed -> redone;
# a run that crashed twice (peak22/failed/ARM.sSEED) is skipped.
P=$S/$TAG; arm=$1 seed=$2; out=$S/out/$TAG/$arm/s$seed
log() { echo "$(date '+%F %T') $*" >> "$P/progress.log"; }
[ -e "$out/done" ] && exit 0
fails=$(cat "$P/failed/$arm.s$seed" 2>/dev/null || echo 0)   # crashed runs get one retry, then are skipped
[ "$fails" -ge 2 ] && exit 0
[ -e "$P/STOP" ] && { log "skip $arm s$seed (STOP)"; exit 0; }
# Guards: wait while hot (> MAXTEMP C, default 80; Ryzen desktop: 90) or on battery; STOP still wins while waiting.
while :; do
  [ -e "$P/STOP" ] && { log "skip $arm s$seed (STOP)"; exit 0; }
  temp=$(cat /sys/class/thermal/thermal_zone*/temp /sys/class/hwmon/hwmon*/temp1_input 2>/dev/null | sort -n | tail -1)
  hot=$(( ${temp:-0} > ${MAXTEMP:-80} * 1000 ))
  bat=0; for f in /sys/class/power_supply/{AC,ADP}*/online; do [ -e "$f" ] && [ "$(cat "$f")" = 0 ] && bat=1; done
  [ $hot = 0 ] && [ $bat = 0 ] && break
  [ "$warned" ] || { log "wait $arm s$seed (hot=$hot battery=$bat)"; warned=1; }
  sleep 60
done
rm -rf "$out"
log "start $arm s$seed"
t=$(date +%s)
"$JOB" "$TAG" "$arm" "$seed" \
  --map skopjelite --demand census --start-hour 8 --duration 3600 --ambulance-depart 900 \
  --demand-scale $SCALE --car-rerouting 300 --stop-after-arrival 300 $EXTRA > /dev/null 2>&1
rc=$?
dur=$(grep -ho "duration = [0-9.]* s" "$out/log" 2>/dev/null | head -1)
if [ "$rc" = 0 ]; then echo 0 > "$out/done"
else mkdir -p "$P/failed"; echo $((fails + 1)) > "$P/failed/$arm.s$seed"; fi
log "$([ "$rc" = 0 ] && echo done || echo FAIL) $arm s$seed rc=$rc wall=$(( $(date +%s) - t ))s amb: ${dur:-did not arrive}"
