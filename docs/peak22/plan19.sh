#!/bin/bash
# plan19.sh: PC runs the main test (peak19, 1.9x, 20 seeds). Kaggle (retried hourly) runs the live-rerouting
# test (live19) as two jobs of 10 seeds. If Kaggle never accepted it, the PC runs live19 after peak19.
# Log: ~/diploma-sumo-runs/live19/plan.log
R=~/diploma-sumo; export LIVE_ARMS="regular_live p100_live p200_live bubble_live bubble_rr"
mkdir -p ~/diploma-sumo-runs/live19; L=~/diploma-sumo-runs/live19/plan.log
log() { echo "$(date '+%F %T') $*" >> "$L"; }
( for i in $(seq 1 24); do
    ok=1
    for part in a b; do
      [ -e ~/diploma-sumo-runs/live19/kaggle_$part ] && continue
      seeds=$([ $part = a ] && echo "1 2 3 4 5 6 7 8 9 10" || echo "11 12 13 14 15 16 17 18 19 20")
      if ARMS="$LIVE_ARMS" SLUG_SUFFIX=-$part "$R/docs/kaggle/push.sh" live19 1.9 "$seeds" 4 >> "$L" 2>&1; then
        touch ~/diploma-sumo-runs/live19/kaggle_$part; log "kaggle accepted live19 part $part"
      else ok=0; fi
    done
    [ $ok = 1 ] && exit
    log "kaggle refused (try $i), retry in 1 h"; sleep 3600
  done ) &
kpid=$!
TAG=peak19 SCALE=1.9 PAR=${PAR:-6} MAXTEMP=${MAXTEMP:-90} "$R/docs/peak22/driver.sh"
log "PC main test peak19 finished"
if [ -e ~/diploma-sumo-runs/live19/kaggle_a ] && [ -e ~/diploma-sumo-runs/live19/kaggle_b ]; then
  log "live19 runs on Kaggle: docs/kaggle/fetch.sh live19 (both parts) when done"
else
  kill $kpid 2>/dev/null; log "kaggle did not take all of live19: PC runs the missing seeds"
  seeds=""; [ -e ~/diploma-sumo-runs/live19/kaggle_a ] || seeds="$seeds $(seq 1 10)"
  [ -e ~/diploma-sumo-runs/live19/kaggle_b ] || seeds="$seeds $(seq 11 20)"
  TAG=live19 SCALE=1.9 ARMS="$LIVE_ARMS" SEEDS="$seeds" PAR=${PAR:-6} MAXTEMP=${MAXTEMP:-90} "$R/docs/peak22/driver.sh"
  log "PC live19 finished"
fi
