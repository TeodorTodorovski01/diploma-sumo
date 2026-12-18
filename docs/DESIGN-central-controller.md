# Design: priority-based central routing and timed preemption

Status: draft, 2026-12-08. Background: [REVIEW-2026-12-08.md](REVIEW-2026-12-08.md).

## Goal

One central controller that, for an ambulance with a severity tier:

1. picks the route,
2. switches the signals on that route at the right moment, so the queue ahead has
   cleared when the ambulance arrives,
3. limits harm to other traffic, more strictly for lower tiers.

The controller sees the world only through two interfaces: traffic **state** in,
signal **commands** out. Today SUMO sits behind both. Later, real Skopje sensors and
signal controllers can replace SUMO without touching the controller.

Non-goals: several ambulances at once, learning-based control, public-transport priority.

## Severity tiers and the priority index

The tier maps to one number, the priority index `p ∈ [0, 1]`. Every policy value is a
function of `p`, so the thesis can sweep `p` and plot a Pareto curve.

| Tier | p | λ (route cost per veh·s of harm) | Signal mode | Max hold | Act horizon |
|---|---:|---:|---|---:|---:|
| P1 (life-threatening) | 1.0 | 0.00 | `EARLY_GREEN` with queue clearance | 40 s | 60 s |
| P2 (urgent) | 0.6 | 0.10 | `EARLY_GREEN`, short hold | 28 s | 44 s |
| P3 (non-urgent) | 0.3 | 0.175 | `EXTEND_ONLY` | 19 s | 32 s |

Formulas (constants are module-level, documented, and tunable):

- `λ(p) = 0.25 · (1 − p)` seconds of ambulance time per vehicle-second of harm.
- Mode: `p ≥ 0.8` → `EARLY_GREEN`; `0.5 ≤ p < 0.8` → `EARLY_GREEN` (limited hold);
  `p < 0.5` → `EXTEND_ONLY`.
- `max_hold(p) = 10 + 30 p` s. `horizon(p) = 20 + 40 p` s.

`EXTEND_ONLY` never cuts a phase short. It only prolongs a green that is already
showing for the ambulance's link, up to `max_hold`.

## Interfaces

```python
class TrafficState(Protocol):
    def travel_time(self, edge: str) -> float: ...        # s, current estimate
    def queue(self, edge: str) -> int: ...                # halting vehicles
    def program(self, tls: str) -> SignalProgram: ...     # active program, phases + durations
    def phase(self, tls: str) -> int: ...
    def state(self, tls: str) -> str: ...                 # e.g. "GGrryy"
    def next_switch(self, tls: str) -> float: ...         # absolute sim time
    def time(self) -> float: ...

class SignalActuator(Protocol):
    def request_green(self, tls: str, link: int, max_hold: float) -> None: ...
    def extend_green(self, tls: str, seconds: float) -> None: ...
    def release(self, tls: str) -> None: ...
    def tick(self, now: float) -> None: ...               # advances transitions
```

- `TraciState` / `TraciActuator` implement them with TraCI.
- `travel_time` falls back to the BPR function `t0 · (1 + 0.15 (v/c)^4)` when an edge
  has no live reading (needed once real, sparse sensors replace SUMO).

## Safe signal transition (`TraciActuator`)

`request_green` runs a small state machine per signal, advanced by `tick`:

1. **Yellow**: every link that is green now and red in the target turns yellow
   (`y`), for the program's own yellow duration (default 3 s).
2. **All-red**: those links turn red for 2 s.
3. **Target green**: the ambulance's link plus every link that is green in the
   program's phase containing that link. Held until `release` or `max_hold`.
4. **Recovery**: back to the original program (`setProgram`) at the phase after the
   target phase, so the normal cycle resumes.

If the ambulance's link is already green, steps 1–2 are skipped. The active program
is read with `getProgram` (fixes the `getAllProgramLogics()[0]` bug).

## Controller loop (`CentralController.step(now)`)

Run every simulation step while the ambulance is in the network.

1. **Route** (every `replan` s, default 10 s): A* over the existing emergency edge
   graph. Cost of edge `e` ending at signal `s`:
   `travel_time(e) + signal_delay(s, p) + λ(p) · harm(s)`.
   - `signal_delay` = transition time if the mode is `EARLY_GREEN`; otherwise the
     expected red wait from the program (red share × mean red / 2).
   - `harm(s)` = queued vehicles on the conflicting approaches × (clearance +
     transition time), in vehicle-seconds.
   - Heuristic: straight-line distance / (max lane speed × ambulance speed factor),
     as today (admissible, so A* returns the least-cost route).
2. **ETA**: running sum of edge costs to each signal on the route.
3. **Schedule**, for the next signal within `horizon(p)`:
   - `clearance = 2 + 2 · queue(approach edge)` s (start-up + 2 s headway per car).
   - `transition = yellow + all-red` if the link is not green, else 0.
   - Act when `ETA ≤ clearance + transition + 2` (2 s margin).
   - `EARLY_GREEN` → `request_green`; `EXTEND_ONLY` → `extend_green`, only if the link is
     green and would switch before the ambulance arrives.
4. **Release** once the ambulance has passed the stop line, or at `max_hold`.
5. **Log** each intervention: signal, start, hold, mode, queue cleared, harm estimate.

## Integration

- New package `centar/ev/`: `policy.py`, `state.py`, `actuator.py`, `controller.py`.
- The graph (`ROUTING_GRAPH`, `EDGES`, `ENDS_AT_SIGNAL`) and the A* heuristic move from
  `control.py` into `ev/graph.py`. `control.py` imports them, so there is one copy.
- `control.py` flags: `--controller {none,fixed,central}` (default `fixed` keeps today's
  behaviour), `--priority {1,2,3}` or `--priority-index p`.
- `scenario.py` flags: the same two, plus `--ambulance-model {plain,bluelight}`.

## Baseline fixes (before any new results)

- Priority off keeps the original signal programs. The 50 s rewrite becomes `--force-cycle`.
- The baseline ambulance route is the fastest path (`net.getFastestPath`).
- `plain` ambulance = no bluelight device (stops at red, gets stuck): baseline B0.
  `bluelight` = device on + `--lateral-resolution 0.8` (rescue lane): baseline B1.
- SUMO runs with `--collision.action warn` and `--tripinfo-output.write-unfinished`.
- The ambulance departs after a warm-up (≥ 600 s on Skopje maps).

## Experiments

Arms, paired on identical seeds:
- B0 and B1 (no controller)
- F (fixed preemption, today's system)
- C-P1, C-P2, C-P3 (central controller)

Metrics: ambulance travel time; other vehicles' total delay (unfinished trips
included); number and length of interventions; ambulance conflicts. Statistics:
median, t-based CI, Wilcoxon. Pareto curve: sweep `p` from 0 to 1.

Research questions:
- RQ1: time saved against B0 and B1.
- RQ2: does the tier bound the harm to other traffic?
- RQ3: does ETA- and queue-timed green beat fixed distance-triggered preemption?

## Tests

- `policy`: values are monotonic in `p`; tier presets match the table.
- `controller` with a fake state and actuator: schedule timing from ETA and queue;
  `EXTEND_ONLY` never calls `request_green`; release after the ambulance passes.
- `actuator` on a small `netgenerate` grid: yellow → all-red → green order, hold ≤ max,
  program restored after release, no ambulance collision with the `plain` model.

## Open risks

- Fixed-time netconvert programs, not Skopje's real UTOPIA plans.
- Queue counts are perfect in SUMO; real detectors are not. A noise option on
  `TrafficState` may be needed for a robustness chapter.
- The `harm` estimate is crude; validate it against measured other-traffic delay.

## Prior work

Shaaban et al. 2019; Dai et al. 2025; Qin & Khan 2012; Wang et al. 2013;
Noori et al. 2016; *Timely and Non-Disruptive Response of EVs* (ACM 2021) /
arXiv 2109.03210; Pospíchal 2021; EMVLight (Su et al. 2022). The contribution claimed:
one severity index drives both route cost and signal policy, evaluated on Skopje
behind state and actuator interfaces.
