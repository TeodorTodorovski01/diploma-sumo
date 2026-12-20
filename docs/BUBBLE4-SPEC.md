# Bubble4: bubble3 (LSRT) plus hold safety, clearance and teleport flags

Source: gen-4 audit, `~/diploma-sumo-runs/analysis/deep/audit/{control,methods}/AUDIT.md` (section 7, R1-R8).
Everything is new code or opt-in: bubble, bubble2, bubble3, p500 and every existing arm behave exactly
as before (same tripinfo body and signals.csv, checked on newcentar seed 101).

## Arms (docs/review-2026-12-08/job.sh)
| arm | flags |
|---|---|
| `bubble4` | `--preempt --controller bubble4 --clearance --sumo-route` |
| `p500S` | `--preempt --controller fixed --preempt-distance 500 --clearance --sumo-route` |
| `bubble3_LSRT_S` | `--preempt --controller bubble3 --bubble3-fixes LSRT --clearance --sumo-route` |
| `*_live` | the same without `--sumo-route` (ambulance replans live) |

Run setup: gen 4 runs to a fixed end, whatever the ambulance does. `scenario.py` always passes
`--end-time = --duration` and `control.py` only stops early on arrival when `--stop-after-arrival >= 0`.
So pass `--duration 3600` and never `--stop-after-arrival` (default -1). No new option needed.

## Bubble4 (`centar/bubble4.py`, `--controller bubble4`)
`Bubble4(Bubble3)` with fixes LSRT always on (`--bubble3-fixes` is ignored). `step()` is its own copy of
Bubble2's. Base classes got only inert hooks (`skip_rings`, `clear`, `Stall.stalled`).
- **R1 one cap for every hold (ring and route): 120 s** (`bubble.MAX_PRESENCE`, the constant p500 uses). A capped
  signal is blocked for `HOLD_BLOCK` 60 s. Reading used: blocked while `now < release + 60 s` AND the ambulance has
  driven < 20 m since the release. Stall rule as p500: while stalled no new route trigger (escalation joins stay); a
  route hold whose stop line is > 50 m ahead is released after 30 s of continuous stall and stays blocked until the
  ambulance has driven 20 m. The bubble3 ring cap R (35 s) still applies to rings.
- **R2** a signal the route still crosses is never a ring (`plan()` skips it). Passed route signals may be rings.
- **R3** a ring promoted to a route hold restarts its cap clock (event `promote`); a route hold that would
  turn into a ring is released. The `since`/`leave` hold accounting is not reset.
- **R4** signals joined only because the escalation level was > 0 leave `joined` when the level returns to 0.
- **R5** `eta_and_queue`: halting cars on all lanes of the route edges after the previous route signal up to this
  signal's approach only. `need(cars, tls) = min(max(lead + STARTUP + HEADWAY*cars + MARGIN, 20), 40 s)`;
  lead = YELLOW (3 s) without `--clearance`, else the clearance switching time (remaining min green + yellow_i + all-red_i).
  Not implemented: "keep E's slow-ambulance ETA for the first signal" (E is not in LSRT).
- signals.csv events added for bubble4: `promote`, `cap`, `stall_release` (the other arms are unchanged).

## Clearance (`centar/clearance.py`, `--clearance`, default off)
Shared by p500/PD (control.py `preempt`), bubble, bubble2, bubble3, bubble4 (join, ring changes, release).
Not for `legacy` (rejected at start). Per signal: HOLD (min green 5 s per link; the last target shown >= 8 s;
skipped when no green has to turn red) -> YELLOW `max(3 s, the program's longest yellow phase)` -> ALLRED (all links r)
`max(2 s, the program's longest all-red phase)` -> target. A release (end of a hold, forced by the cap without the
8 s wait) is the same sequence ending in the program's recovery phase. Green onsets are tracked per link every step;
for a signal not seen before, getSpentDuration gives a lower bound. Every state set is logged to
`transitions.csv` (`time,tls,stage,state`; stages YELLOW, ALLRED, TARGET, PROGRAM (normal program with some links forced red), RELEASE, PREEMPT).

## D: teleports (`centar/teleports.py`, always on when the run has an output dir)
`teleports.csv`: one row per teleport (time, vehicle, edge, metres ahead of the ambulance on its route) and one row
per ambulance stop (speed < 0.5 m/s), `teleport_resolved = 1` if the stop ended 0-15 s after a teleport of the ambulance
or of a vehicle <= 300 m ahead. Observation only. The edge of a teleported vehicle is read with `vehicle.getRoadID`
(best effort, empty when TraCI cannot tell).

## Invariants: `centar/check_holds.py RUN_DIR`
No bubble hold lasts > 120 s (+2 s; a `promote` restarts the clock). With `--clearance`: every YELLOW lasts >= 3 s
and is followed by an ALLRED >= 2 s; a target change without them cuts no green. The 5 s min green is not checkable
offline. For p500S the hold check has nothing to check (fixed arms log no holds).

## Not in this build
- **E (dark standby signals): deferred, gated.** Needs first: OSM/imagery check of 247268795, and set-B route counts
  crossing the two junctions (audit R11).
- R7 (`jmDriveRedSpeed`, red-crossing log), R9 (SSM), R10-R13 are analysis or later work.
