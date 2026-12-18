# SUMO crash investigation (rush hour, `--car-rerouting 300`)

Date 2026-12-18. Runs are in `/home/ttodorovski/diploma-sumo-runs/out/crashfix/`.

## Symptom
Skopje Lite, 2.2x demand, `--car-rerouting 300`: some seeds die in `control.py` with
`FatalTraCIError: Connection closed by SUMO` (then `CalledProcessError`). Crashing runs from the
old batch (`out/slrr_2.2/`): regular s2 (t=1671), regular s3 (t=1643), bubble_sumo s3 (t=1784),
fixed_sumo s1 (t=2150). Deterministic per seed. SUMO printed no error message.

## Cause (as far as known)
- It is a crash inside the `sumo` binary, not in our Python. A plain `sumo` run with the same options
  and the same route files, no TraCI and no `control.py`, dies too: exit code 135 = SIGBUS, in the
  main thread, shallow stack (gdb: `Program received signal SIGBUS`; the release binary has no symbols,
  so no function names).
- It needs car rerouting (never seen without it). Memory corruption or a use of a stale object,
  triggered by one specific trajectory: the very same crash moves in time when the run is changed
  slightly (1.28 + TraCI: t=1643; 1.28 plain: t=1936; 1.29 + TraCI: t=1784).
- We did not find the exact bug. Honest status: the fix below avoids it on the seeds tested, it does
  not prove the bug is gone.

## What was tried
Seed 3 / regular unless noted. "plain" = bench without TraCI (`gdb/t.sh`), same options as control.py.

| seed (arm) | SUMO | option | finished? | amb duration |
|---|---|---|---|---|
| s3 regular (TraCI) | 1.28.0 | none (repro) | no, dies t=1643 | - |
| s3 regular (plain) | 1.28.0 | none | no, SIGBUS t=1936 | - |
| s3 regular (plain) | 1.28.0 | `--threads 1 --device.rerouting.threads 1` | no, SIGBUS t=1936 | - |
| s3 regular (TraCI) | 1.29.0 | none (venv129) | no, dies t=1784 | - |
| s3 regular (plain) | 1.28.0 | `--device.rerouting.synchronize true` | yes | n/a (no TraCI) |
| s3 regular (plain) | 1.28.0 | `--routing-algorithm astar` | yes | n/a |
| s3 regular (TraCI) | 1.28.0 | `--car-routing-algorithm astar` | yes | ambulance never arrives (stuck in a junction from ~t=1500, was stuck in the old run too) |
| s2 regular (TraCI) | 1.28.0 | astar | yes | 1645 s |
| s3 bubble_sumo (TraCI) | 1.28.0 | astar | yes | not arrived |
| s1 fixed_sumo (TraCI) | 1.28.0 | astar | yes | 1453 s |

Conclusions: a newer SUMO (1.29) does not fix it; threads are not involved (rerouting is already
single-threaded by default and forcing it changes nothing). `astar` fixes all 4 crashing seeds.
`synchronize` also passed on the one seed it was tried on (plain only), so the fix is more likely
"any change of the rerouting calls moves the run off the crashing path" than a clean root cause.
A real SUMO bug report would need a debug-symbol build; not done.

## The fix
New option `--car-routing-algorithm {dijkstra,astar}` (default `dijkstra` = SUMO's own default, so
nothing changes unless you pass it). With `--car-rerouting N` it adds `--routing-algorithm <algo>`
to SUMO. It only affects the cars' rerouting devices; the ambulance (no rerouting device) and the
own-route search (`--search-algorithm`) are untouched. Use `astar` for rush-hour batches.

Commands:
```
export S=/home/ttodorovski/diploma-sumo-runs/out/crashfix
/home/ttodorovski/diploma-sumo-runs/job_fix.sh TAG ARM SEED --map skopjelite --demand census \
  --start-hour 8 --duration 2700 --ambulance-depart 900 --demand-scale 2.2 --car-rerouting 300 \
  --car-routing-algorithm astar
```
(`job_fix.sh` = copy of `docs/review-2026-12-08/job.sh` with a `VENV=` override; the repo's own
`job.sh` accepts the same extra arg, since scenario args are passed through.)

## Did results change vs old runs?
Yes, per run, because the trajectory differs (astar breaks ties differently than dijkstra).

| run | old (dijkstra) | astar |
|---|---|---|
| bubble_sumo s1 | 958 s | 846 s |
| bubble_rr s2 | 789 s | 904 s |

So single-seed ambulance times move by 10-15 % in either direction. This looks like ordinary chaotic
spread of a 17k-vehicle sim, not a systematic bias (one up, one down), but two runs cannot prove it.
Do not mix old (dijkstra) and new (astar) runs inside one comparison; rerun a batch fully with
astar, or fully without it (crashing seeds then drop out). The old crashed seeds should be rerun with astar.

## Code diff
`centar/control.py`: new argparse option + `"--routing-algorithm", options.car_routing_algorithm`
in the `--car-rerouting` branch. `centar/scenario.py`: same option, forwarded to control.py next to
`--car-rerouting`. Not committed (the files already carry other uncommitted changes).
`venv/bin/python -m unittest discover -s tests`: 11 tests OK.

## Not done
No symbolized backtrace (no debug build); `adaptation-steps/interval` and teleport options not tried
(astar already worked); synchronize not run through TraCI; 1.29 venv (`venv129`, also needs
`pip install traci sumolib geopandas pyproj shapely pandas scipy`) kept but not used for the fix.

## 2026-12-18: the trigger is the bluelight reaction distance
peak19 (1.9x, astar, reactiondist 150): 6 of 15 runs crashed (SIGSEGV/SIGBUS inside sumo, same stack frames
#3-#9 every time), mostly preempt arms. Deterministic: p100 s2 crashed at t=1900 again.
Re-runs of 3 crash cases (crashtest.sh, SUMO_OVERRIDE hook in control.py):

| case | as is | --collision.action teleport | --device.bluelight.reactiondist 25 |
|---|---|---|---|
| p100 s2 | crash t=1900 | crash t=1900 | ok, ambulance 1184 s |
| p300 s2 | - | crash t=1929 | ok, 1586 s |
| p200 s1 | - | crash t=1389 | ok, 1346 s |

Likely cause: the bluelight device swaps vehicle types of every car within reactiondist; at 150 m that is many
more swaps while rerouting reads the types. Fix: reactiondist 25 (SUMO default, realistic, real-world.md s.8).
peak19 and the first live19 Kaggle jobs (150 m) are abandoned; reruns: main19 (PC), live19 (Kaggle).
