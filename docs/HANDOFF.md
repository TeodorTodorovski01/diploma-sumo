# HANDOFF: diploma-sumo on the big PC (2026-12-18)

You are continuing work from a Claude session on the laptop. This PC (Ryzen 5 3600, 12 threads, 15 GB RAM)
now runs all simulations. Your memory (`~/.claude/projects/-home-ttodorovski/memory/`) has
`diploma-sumo-map.md`, `big-pc.md` and `resume-the-run.md`. Read them first.

## What the thesis is
Ambulance on Skopje roads in SUMO, controlled through TraCI. The question: how much does giving the ambulance
green lights help, compared with a siren alone?

## The three scenarios (decided by the user, don't change them)
The siren (SUMO bluelight: may pass red, cars form a rescue lane) is on in EVERY arm. A plain or "stuck"
ambulance is out of the thesis. Arms are in `docs/review-2026-12-08/job.sh`.

| Arm | Meaning |
|---|---|
| `regular` | siren only, no access to signals |
| `p050 p100 p150 p200 p300 p500` | + fixed preemption: next signal green at N m (sweep to find the best distance) |
| `bubble` | + dynamic bubble: next 3 signals on the route + 1 ring of connected signals (signals only), trigger = queue-clear time vs ETA, or within 120 m |

- Main test: all arms on the same SUMO route (`--sumo-route`).
- Second test (kept, run later): live replanning `regular_live`, `pNNN_live`, `bubble_live`, `bubble_rr`.
- Bubble trigger timing stays as is for now. Real systems use an ETA trigger (~30 s); options are in
  `docs/research/bubble-review.md`.

## State of the code (uncommitted on branch Claudes-Plan, copied here by rsync)
Done and tested (11 unit tests OK, Centar smoke runs OK, identical results on laptop and this PC):
1. Crash fix: SUMO 1.28 and 1.29 crash (SIGBUS) with car rerouting on the default router. The new option
   `--car-routing-algorithm astar` avoids it (default stays dijkstra). See `docs/research/crash-investigation.md`.
   The batch passes it through `~/diploma-sumo-runs/peak22/extra_args`.
2. Yellow fix:
   - Fixed preempt and bubble now both show 3 s of yellow before cutting a green.
   - The bubble no longer cuts a running yellow short and freezes its target during yellow.
   - Bubble release goes through yellow (`bubble.settle()` runs every step, also after the ambulance arrives).
   - Fixed preempt uses the active program, not `[0]`.
3. `centar/amb.rou.xml` now has `has.rerouting.device=false`. Before, `--car-rerouting` on Centar rerouted the
   ambulance. Skopje maps already had the flag.
4. `job.sh`: arms renamed (see above); `REPO` can be overridden for frozen copies.
5. `requirements-lock.txt` = the exact venv (`pip install -r requirements-lock.txt`).

NOT committed or pushed yet. The user approved commit + push of branch Claudes-Plan. `gh auth login` must be
done on this PC first (the user does it). Read `git diff` once before committing: several scripted edits.

## OPEN DECISION: ask the user before starting the batch
Preempt (extend loop in `control.py preempt()`) and bubble ring 1 hold the ambulance's green with NO time limit.
When the junction ahead is jammed, the ambulance waits at a green for minutes while cross traffic starves.
- Centar, new code: preempt 533 s / 452 s vs regular 291 / 238 s.
- The old code shows the same (459 s on seed 3), so this is a design flaw, not caused by the yellow fix.

Proposed: cap the hold at 30 s (or 60 s) for BOTH preempt and bubble, then return to the normal program with
yellow. The user's answer is pending: implement it, smoke-test on Centar (seeds 1-3, compare to the numbers
above), then start.

## Run the full peak test (160 runs)
Skopje Lite, 2.2x peak, cars reroute every 300 s, arms regular + p050..p500 + bubble, 20 seeds.
```
PAR=5 MAXTEMP=90 nohup ~/diploma-sumo/docs/peak22/driver.sh >/dev/null 2>&1 &
~/diploma-sumo/docs/peak22/status.sh                 # progress
touch ~/diploma-sumo-runs/peak22/STOP                # stop gently (running sims finish)
```
- Outputs: `~/diploma-sumo-runs/out/peak22/ARM/sSEED/`. Log: `~/diploma-sumo-runs/peak22/progress.log`.
- "Resume the run" = relaunch the same driver command. It skips runs with a `done` marker and retries crashed
  runs once. NEVER wipe outputs or start over.
- The driver freezes a copy of `job.sh` into `~/diploma-sumo-runs/peak22/` on first start. Editing the repo's
  `job.sh` is safe afterwards; delete the frozen copy only between batches.
- Each run takes ~30-38 min at 2.2x. PAR=5 is a guess: watch RAM (`free -g`) on the first 5 runs, keep 2 GB free,
  lower PAR if needed. A Ryzen at 85-90 C under load is normal (Tctl max 95).
- Never put runs under /tmp (tmpfs = RAM). Never `pkill -f` patterns that match your own shell; use PIDs.

## Then
1. Analyse: `docs/review-2026-12-08/collect.py` -> CSVs. Report the best preempt distance (also as ETA in
   seconds), bubble vs best preempt vs regular, paired by seed, arrival rate (ambulance may not arrive), and
   cost to cars.
2. Explainer PDF v2: `docs/report/` (Codex wrote v1, 7 pages, too thin). Fill the two "Pending" sections from
   `docs/research/bubble-review.md` and `crash-investigation.md`, add `discrete-systems.md` and
   `weighted-graphs.md`, more figures. Brief: `docs/report/BRIEF.md`.
3. Other review findings, not fixed yet (`docs/research/bubble-review.md`):
   - ring-1 has no latch, so signals get taken and released repeatedly
   - the queue estimate counts every lane
   - `signals.csv` can't measure side-street delay or recovery time
   - no tests for `DynamicBubble` itself

## Research notes (docs/research/)
- `real-world.md`: real systems use ETA triggers (~30-46 s, ~250 m); no standard gives a distance.
- `papers.md`: no published work controls the neighbour ring around the route, so that is the thesis's novel part.
- `discrete-systems.md`: discrete-event framing; Petri-net EV papers: Huang et al. 2015 is the closest prior work.
- `weighted-graphs.md`: road graph and routing; EMVLight (Su et al. 2023) is the closest routing+preemption work.
  Note: SUMO edge times include red-light waits, so the live replanner avoids signalised roads.
- Many claims are tagged [UNVERIFIED]; check them before they go into the thesis.

## Tools on this PC
- venv: `~/diploma-sumo/venv` (SUMO 1.28, not on PATH).
- Tests: `venv/bin/python -m unittest discover -s tests`.
- VS Code: flatpak `com.visualstudio.code`.
- Not set up yet: OmniRoute, Copilot CLI, Codex CLI (the free line-1 models from CLAUDE.md). Ask the user
  before relying on them.
