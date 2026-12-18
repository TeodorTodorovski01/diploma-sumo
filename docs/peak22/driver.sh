#!/bin/bash
# Full peak test: 8 arms x 20 seeds, 3 in parallel, seed by seed (each finished seed is a complete paired set).
# Start / resume:  PAR=3 nohup ~/diploma-sumo/docs/peak22/driver.sh >/dev/null 2>&1 &   (PAR = sims in parallel, MAXTEMP = heat-guard C)
# Other demand:    TAG=peak16 SCALE=1.6 (state in ~/diploma-sumo-runs/$TAG/, extra_args copied from peak22)
# Stop gently:     touch ~/diploma-sumo-runs/$TAG/STOP   (running sims finish, no new ones start)
# Progress:        ~/diploma-sumo/docs/peak22/status.sh   (state + logs live in ~/diploma-sumo-runs/peak22/)
# Resume never starts over: runs with a done marker are skipped.
export S=${S:-~/diploma-sumo-runs}
export TAG=${TAG:-peak22} SCALE=${SCALE:-2.2}
export P=$S/$TAG REPO=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$P"
[ -e "$P/extra_args" ] || cp "$S/peak22/extra_args" "$P/extra_args" 2>/dev/null
# Frozen copy of job.sh (made on first start), so editing the repo can't break a running batch.
[ -e "$P/job.sh" ] || cp "$REPO/docs/review-2026-12-08/job.sh" "$P/job.sh"
export JOB=$P/job.sh
export EXTRA=$(cat "$P/extra_args" 2>/dev/null)  # crash-fix options, if any
cd "$P" || exit 1
rm -f "$P/STOP"
echo "$(date '+%F %T') driver start (pid $$, TAG=$TAG SCALE=$SCALE, PAR=${PAR:-3}, MAXTEMP=${MAXTEMP:-80}) extra='$EXTRA'" >> progress.log
jobs() {
  for s in ${SEEDS:-$(seq 1 20)}; do   # SEEDS="13 14 15" runs only those
    # ARMS="..." picks other arms (e.g. the live-rerouting test)
    for a in ${ARMS:-regular p050 p100 p150 p200 p300 p500 bubble}; do echo "$a $s"; done
  done
}
# Pass 2 retries runs that crashed once (done runs and twice-failed runs are skipped by run_one.sh).
for pass in 1 2; do
  [ -e "$P/STOP" ] && break
  jobs | xargs -P "${PAR:-3}" -L 1 "$REPO/docs/peak22/run_one.sh"
done
echo "$(date '+%F %T') driver end" >> progress.log
