#!/bin/bash
# Full peak test: 8 arms x 20 seeds, 3 in parallel, seed by seed (each finished seed is a complete paired set).
# Start / resume:  PAR=3 nohup ~/diploma-sumo/docs/peak22/driver.sh >/dev/null 2>&1 &   (PAR = sims in parallel, MAXTEMP = heat-guard C)
# Stop gently:     touch ~/diploma-sumo-runs/peak22/STOP   (running sims finish, no new ones start)
# Progress:        ~/diploma-sumo/docs/peak22/status.sh   (state + logs live in ~/diploma-sumo-runs/peak22/)
# Resume never starts over: runs with a done marker are skipped.
export S=~/diploma-sumo-runs
export P=$S/peak22 REPO=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$P"
# Frozen copy of job.sh (made on first start), so editing the repo can't break a running batch.
[ -e "$P/job.sh" ] || cp "$REPO/docs/review-2026-12-08/job.sh" "$P/job.sh"
export JOB=$P/job.sh
export EXTRA=$(cat "$P/extra_args" 2>/dev/null)  # crash-fix options, if any
cd "$P" || exit 1
rm -f "$P/STOP"
echo "$(date '+%F %T') driver start (pid $$, PAR=${PAR:-3}, MAXTEMP=${MAXTEMP:-80}) extra='$EXTRA'" >> progress.log
for s in $(seq 1 20); do
  for a in regular p050 p100 p150 p200 p300 p500 bubble; do echo "$a $s"; done
done | xargs -P "${PAR:-3}" -L 1 "$REPO/docs/peak22/run_one.sh"
echo "$(date '+%F %T') driver end" >> progress.log
