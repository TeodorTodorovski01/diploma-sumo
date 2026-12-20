#!/bin/bash
# job.sh TAG ARM SEED [scenario args...]  -> $S/out/TAG/ARM/sSEED
# Runs the repo's own scenario.py; every output goes to $S, never into the repo.
S=${S:?set S to a work dir}
REPO=${REPO:-$(cd "$(dirname "$0")/../.." && pwd)}
tag=$1 arm=$2 seed=$3; shift 3
out=$S/out/$tag/$arm/s$seed; mkdir -p "$out"
case $arm in
  # Main test: siren in every arm (passes red, rescue lane), same SUMO route; only signal control differs.
  regular)      a="--no-preempt --sumo-route";;                          # real ambulance, no signal access
  preempt)      a="--preempt --controller fixed --sumo-route";;           # + green for the next signal at 120 m
  p[0-9][0-9][0-9]) a="--preempt --controller fixed --sumo-route --preempt-distance ${arm:1}";;  # at N m (sweep p050..p500)
  PD)           a="--preempt --controller fixed --sumo-route --preempt-distance dynamic";;  # docs/PD-SPEC.md
  bubble)       a="--preempt --controller bubble --sumo-route";;          # + dynamic bubble (3 signals ahead, 1 neighbour ring)
  bubble2)      a="--preempt --controller bubble2 --sumo-route";;         # bubble with just-in-time take-over (docs/BUBBLE2-SPEC.md)
  legacy_bubble) a="--preempt --controller legacy --sumo-route";;      # prior-art route preemption (docs/LEGACY-BUBBLE-SPEC.md)
  # Generation 4 (docs/BUBBLE4-SPEC.md). Keep these above the bubble3_ globs: bubble3_LSRT_S would match them.
  bubble4)      a="--preempt --controller bubble4 --clearance --sumo-route";;
  p500S)        a="--preempt --controller fixed --preempt-distance 500 --clearance --sumo-route";;
  bubble3_LSRT_S) a="--preempt --controller bubble3 --bubble3-fixes LSRT --clearance --sumo-route";;
  bubble4_live) a="--preempt --controller bubble4 --clearance";;
  p500S_live)   a="--preempt --controller fixed --preempt-distance 500 --clearance";;
  bubble3_LSRT_S_live) a="--preempt --controller bubble3 --bubble3-fixes LSRT --clearance";;
  # bubble3 = bubble2 + fix letters (docs/BUBBLE3-SPEC.md)
  bubble3_[LSRTEQ]*_live) l=${arm#bubble3_}; a="--preempt --controller bubble3 --bubble3-fixes ${l%_live}";;
  bubble3_[LSRTEQ]*) a="--preempt --controller bubble3 --bubble3-fixes ${arm#bubble3_} --sumo-route";;
  # Second test: same three, ambulance replans its route live every 30 s.
  regular_live) a="--no-preempt";;
  preempt_live) a="--preempt --controller fixed";;
  p[0-9][0-9][0-9]_live) a="--preempt --controller fixed --preempt-distance ${arm:1:3}";;
  PD_live)      a="--preempt --controller fixed --preempt-distance dynamic";;
  bubble_live)  a="--preempt --controller bubble";;
  bubble_rr)    a="--preempt --controller bubble --route-cost bubble";;   # replans on the bubble's predicted times
  legacy_live)  a="--preempt --controller legacy";;
  bubble2_live) a="--preempt --controller bubble2";;
  # Legacy names, kept so old result folders can be re-run. NOTE: before 2026-12-18 "bubble" meant bubble_live.
  stuck)        a="--no-preempt --sumo-route --ambulance-model plain";;
  fixed)        a="--preempt --controller fixed";;
  fixed_plain)  a="--preempt --controller fixed --ambulance-model plain";;
  bubble_plain) a="--preempt --controller bubble --ambulance-model plain";;
  bubble_sumo)  a="--preempt --controller bubble --sumo-route";;
  fixed_sumo)   a="--preempt --controller fixed --sumo-route";;
  f[0-9][0-9][0-9]) a="--preempt --controller fixed --preempt-distance ${arm:1}";;
  l[0-9]d[0-9]) a="--preempt --controller bubble --bubble-lookahead ${arm:1:1} --bubble-depth ${arm:3:1}";;
  *) echo "unknown arm $arm" >&2; exit 2;;
esac
source "$REPO/venv/bin/activate"
python "$REPO/centar/scenario.py" --seed "$seed" --accident-probability 0 $a --output-dir "$out" "$@" > "$out/log" 2>&1
rc=$?
echo "$tag $arm $seed rc=$rc"
exit $rc   # run_one.sh marks a run done only on 0
