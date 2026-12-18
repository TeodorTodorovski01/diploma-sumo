# HANDOFF: diploma-sumo, clean start (2026-12-18, 23:15)

Branch `renesance` (pushed). Big PC runs everything. Nothing is running on the PC now.

## The thesis question
Ambulance in Skopje (SUMO + TraCI). Does signal priority help, compared with a siren alone?
Arms: `regular` (siren only), `pNNN` (fixed preemption at N m), `bubble` (dynamic bubble: next 3 route signals
+ all signals at the junctions around them; idea = a small bubble the ambulance rushes through).

## Facts that are true now (verified)
- SUMO 1.28 crashes (use-after-free inside sumo, always at pc 0xa0a9cc) in ~20% of runs with car rerouting.
  It is deterministic per run and NOT fixed by any setting tried (astar router, collision teleport,
  siren range 25 m), nor by SUMO 1.29 (newest). Crashed runs must be reported, not hidden.
- Siren reaction range is 25 m (user decision; ~30 m in-car audibility). 150 m is not used any more.
- Demand 1.9x on Skopje Lite (pilot: ambulance arrives, ~2% teleports). Cars reroute every 300 s.
- Runs stop 300 s after the ambulance arrives (`--stop-after-arrival 300`), limit 3600 s.
- Seed rule: the ambulance route must have >= 5 traffic lights, counted before simulating.
  Run seed s uses route seed s+2. Sets in `docs/peak22/seeds_main19.txt`. Seeds 21/22 had 0/1 signals.
- `scenario.py` execs `control.py` (saves ~0.35 GB per run). `job.sh` returns the real exit code.
- Kaggle works (account teodortodorovski, 4 cores, 31 GB). `docs/kaggle/push.sh` / `fetch.sh`.

## Bubble: what is in the code and what is known
- Code: latch (route signal held until passed), queue = longest lane, release serves longest wait,
  stall -> widen +1 ring per 10 s, max hold 120 s then 120 s lockout, clear-the-blocker rule (commit 37bf2e3).
- Seed 1: new bubble 1091 s vs regular 1408, p100 1074 (seed 1 was used to design the blocker rule).
- Seed 3: ambulance stuck behind a 38-car queue at junction 6279239562 (route signal, green, road beyond full).
  Bubble stuck ~12 min there vs regular ~4.5 min: the bubble probably feeds the jam ahead. NOT fixed.
- The bubble was never validated on Skopje before batches started. Do that first next time (GUI + 3-5 seeds).

## Data that exists (`~/diploma-sumo-runs/out/main19/`)
Valid (25 m, current code for these arms): regular and p050..p500 on seeds 1-3.
| seed | regular | p050 | p100 | p150 | p200 | p300 | p500 |
|---|---|---|---|---|---|---|---|
| 1 | 1408 | crash | 1074 | 1410 | 1346 | crash | 1245 |
| 2 | 1450 | 1160 | 1184 | 1561 | 1341 | 1586 | 1370 |
| 3 | 2517 | no arrival | 2668 | no arrival | no arrival | no arrival | 2150 |
Bubble runs in main19 are old code or crashed: redo. `peak19/`, `peak22/`: old settings, do not use.

## Still running
Kaggle `diploma-sumo-live19-a` / `-b` (live-rerouting test, commit 5104e29, OLD bubble code for
bubble_live/bubble_rr). Non-bubble live arms are usable. Delete with `kaggle kernels delete USER/SLUG -y`.

## User decisions
- Fewer preemption arms: keep `p100` and `p500` (were best/near-best on seeds 1-3).
- Data must be true and honest. The bubble is the essential part, but no tuning toward a wanted result.
- When asked for an ETA: a table first (job | progress | expected done), then the problems.

## Proposed clean plan (ask the user before starting)
1. Watch the bubble in the GUI on seeds 1 and 3 with the user (`~/diploma-sumo-runs/gui/run_gui.sh`),
   agree what it should do in the "jam on the route ahead" case.
2. Fix only what the user agrees with; check 3-5 seeds in the GUI/headless before any batch.
3. Batch: arms regular, p100, p500, bubble on the 20 seeds of set A (80 runs, ~2.5 h at 8 parallel),
   then set B for an honest fresh-seed check. Report crashes and non-arrivals per arm.
4. Analysis: `docs/review-2026-12-08/collect.py`; compare cars' cost over a common time window per seed.

## How to run
- Batch: `TAG=main19 SCALE=1.9 SEEDS="..." ARMS="regular p100 p500 bubble" PAR=8 MAXTEMP=90 setsid nohup docs/peak22/driver.sh </dev/null >/dev/null 2>&1 &`
  (always `setsid ... </dev/null`, or it dies with the shell). Live pool: `docs/peak22/autoscale.sh`.
- Stop gently: `touch ~/diploma-sumo-runs/main19/STOP`. Status: `TAG=main19 docs/peak22/status.sh`.
- Tests: `venv/bin/python -m unittest discover -s tests` (16 OK).
