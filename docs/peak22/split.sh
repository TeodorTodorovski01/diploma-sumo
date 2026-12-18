#!/bin/bash
# split.sh TAG SCALE: PC runs seeds 1-14; Kaggle (retried hourly) runs 15-20; if Kaggle never starts,
# the PC runs 15-20 after its own part. Log: ~/diploma-sumo-runs/$TAG/split.log
export TAG=$1 SCALE=$2; R=~/diploma-sumo; L=~/diploma-sumo-runs/$TAG/split.log; mkdir -p ~/diploma-sumo-runs/$TAG
log() { echo "$(date '+%F %T') $*" >> "$L"; }
( for i in $(seq 1 12); do
    if "$R/docs/kaggle/push.sh" "$TAG" "$SCALE" "15 16 17 18 19 20" 4 >> "$L" 2>&1; then
      touch ~/diploma-sumo-runs/$TAG/kaggle_started; log "kaggle accepted seeds 15-20"; exit; fi
    log "kaggle refused (try $i), retry in 1 h"; sleep 3600
  done ) &
SEEDS="$(seq 1 14)" PAR=${PAR:-6} MAXTEMP=${MAXTEMP:-90} "$R/docs/peak22/driver.sh"
log "PC seeds 1-14 finished"
if [ -e ~/diploma-sumo-runs/$TAG/kaggle_started ]; then log "seeds 15-20 are on Kaggle: run docs/kaggle/fetch.sh $TAG when it is done"
else kill %1 2>/dev/null; log "kaggle never started: PC runs 15-20"
  SEEDS="$(seq 15 20)" PAR=${PAR:-6} MAXTEMP=${MAXTEMP:-90} "$R/docs/peak22/driver.sh"; log "PC seeds 15-20 finished"; fi
