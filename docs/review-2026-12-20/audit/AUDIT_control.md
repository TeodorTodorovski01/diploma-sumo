# Audit: generation-3 controller (bubble3_LSRT) and the proposed generation 4 (GEN4_PLAN.md)

Auditor role: senior signal-control engineer / SUMO-TraCI reviewer. Date 2026-12-21. SUMO 1.28.0.
Read-only on `~/diploma-sumo`, `~/diploma-sumo-runs/{b3,out}`. All experiments ran in
`~/diploma-sumo-runs/analysis/deep/audit/control/scratch/` (scripts kept there: `holds.py`, `buga.py`, `bugb.py`,
`bugb_rt.py`, `redtest/`, `netE/`).
Skills applied: implement-emergency-vehicle-preemption (FSM NORMAL→YELLOW→ALLRED→EVGREEN→RECOVER, 3-config design,
log-and-verify clearance), implement-transit-signal-priority (why the EVP path cannot reuse a phase-perturbation path; offset
drift), compare-unsignalized-intersection-control-types (verify right-of-way from the compiled request/foes bits, not intent),
analyze-intersection-safety-with-ssm (SSM device setup, type codes, the type-111 artefact), sumo-core, sumo-output.

Tags: **[M]** measured by me this round, **[C]** read in code, **[O]** professional opinion.

## 0. Headline

1. **All 4 bugs in r1_claudeB are real** [C+M]: (a) has a 10-line reproduction, (b) and (c) were reproduced from data, and
   the "route holds uncapped" bug shows in the data as 8 holds of 120 s or more (p500's own cap is 120 s). I found a **fifth
   cause of the long holds** [C+M]: `need()` has no upper bound. With Q it counts every halting car on every lane of
   the whole path, so signals are taken over at ETA 46-68 s while the ambulance stands in a jam. Five triggers are this
   bug alone; four more late triggers in s23 come from bugs a and c.
2. **Plan item X rests on a false premise** [M]. The "regular" arm already lets the ambulance run red: the bluelight
   device makes SUMO 1.28 drive through red, at practically full speed. In the regular runs the ambulance was never
   first in line at a red (0 of 121 samples). `jmDriveAfterRedTime` does not mean "go after waiting N s". It means "the red
   is younger than N s", so the proposed setting would do nothing. The real realism gap is the opposite one: the
   ambulance crosses red **too fast**, with near-misses (PET 0.54 s in a toy test).
3. **Takeovers skip all-red and minimum green** [C]. The net's own programs have 54 all-red phases and 6 yellows of 4-5 s
   [M]. Both preempting arms share this flaw, so the comparison is fair but not deployable. Item S is needed.
4. **Idea E is feasible in SUMO 1.28, but plain `--tls.set` silently corrupts the network** [M]. At
   cluster_293900281_3815654738 it **flips right-of-way in dark mode**: the major tertiary goes from 1.3 to 71.7 s loss per vehicle,
   and the ambulance's own minor street gains priority in every arm. Fix: `rightOfWay="edgePriority"`. Even a plain
   `netconvert -s` round trip changes right-of-way rows at 7 other junctions. So **every gen-4 arm must run on one rebuilt
   net**, and the gen-3/ns20 runs cannot be reused as gen-4 baselines.
5. **At 247268795 the merge gap is the bottleneck, and the compiled net makes the ramp yield to both major lanes** [M].
   In s6 and s23 during the stop windows, the exit 465617661#0 runs at 12.8-13.1 m/s with 2-5% occupancy. The ramp
   465617657 sits at 0.1-1.2 m/s with 9-64% occupancy, and the major road is free (about 13 m/s, 2-4% occupancy). Its
   request row (link 0 response `110`) makes the 1-lane ramp **yield to both lanes** of the major road, although it only
   merges into lane 0. That kills the mechanism of idea M (moving major cars to lane 1 frees nothing). It also raises a
   model-validity question: one junction holds 32% of all LSRT stopped time and may be a netconvert artefact (check OSM or
   aerial imagery for an acceleration lane). E at this junction is plausible and cheap for cars (low major flow), but it
   is site-specific.
6. Overall: build gen 4 with P (extended), S, D, the corrected X, and H (clustered analysis). Treat E as a gated
   case-study arm, not as a headline. The exact verdict line is in section 6.

## 1. Bugs: confirmed, with file:line

Line numbers refer to the frozen copy `~/diploma-sumo-runs/b3/code/centar/`.

| # | Bug | Where | Evidence |
|---|---|---|---|
| a | Ring→route promotion escapes the 35 s R cap | `bubble3.py:84` checks only `info["ring"]` (current ring); `bubble.py:223` sets `since` once in `_join`; `bubble2.py:75` skips `_join` for already-active tls, so a promoted hold keeps running | [M] `scratch/buga.py`: `gate({'X':{'ring':0}}, t)` with `active['X'].since=0` keeps X at t=36, 100, 400 s and never blocks it; a ring Y with the same `since` is blocked at 36 s. Data [M] `holds.py`: 2 promotions in 20 runs (both s23) → holds of **360 s and 362 s** |
| a' | Route holds have no cap at all (no max presence in any bubble path) | `bubble2.py:53-78` step; MAX_PRESENCE used only in `control.py:340` (p500) | [M] 194 route holds, 7431 s; 13 holds ≥ 60 s, **8 holds ≥ 120 s**; longest non-promoted route hold 346 s (s23 joinedS_1839677183) |
| b | A signal on the ambulance's future route can become a ring and show red on the route approach | `bubble.py:171` `blocked=set(route)` keeps ring `from` edges off the route, but `bubble.py:183` only excludes `hit[0] in plan` (window), not route signals beyond the window; `target()` `bubble.py:200-207` reds everything except `from` | [M] static (`bugb.py`): 103 (signal, route position) exposures at base depth in **19/20 routes** (248 incl. escalation levels); this is plan-level exposure. Realised (`bugb_rt.py`, capped at the first trigger): 5 holds, **≈70 s of red on the ambulance's own future approach** (s19 22 s, s23 26+11+4 s, s9 7 s), matching r1_claudeB |
| c | A signal joined during escalation stays joined after the level drops to 0 | `bubble2.py:63` `if self.level or eta <= self.need(cars)`; `self.joined` only shrinks at `bubble2.py:59` when the signal leaves the plan | [M] s23: the only escalation (1909→1913) joins joinedS_1839677183 at ETA 68 s; held **346 s** |
| e (new) | `need()` unbounded and over-counted: triggers 46-68 s ahead while the ambulance is stuck | `bubble2.py:37-39` `need = 3+2+2·cars+5`, no cap; `bubble3.py:44-46` (Q) sums halting cars over **all lanes of every route edge up to the signal**, including cars that intermediate signals must discharge | [M] 9 triggers at ETA > 40 s. 5 of them are bug e alone: s19 ×2 (holds 63 s and 88 s), s30 (172 s), s6 ×2 (125 s each). The other 4 (s23 at 1909 ×2, 1942, 1953) are bugs c and a. Mechanism: Q inflates `need` (≥ 18 halting cars gives need ≥ 46 s). E only makes a stopped ambulance's ETA larger (min(dist, 60 s)), so it delays joins rather than causing them. The s30 holds of 223 s and 217 s and the s19 hold of 113 s have no late trigger: they are stall/gridlock holds (bug a', fixed by R1). Correctness issue, not a tuning issue |
| f (minor) | If the target changes during the 3 s yellow (e.g. a promotion within 3 s of join), links green under the old target go G→r with no yellow | `bubble.py:232-247` applies the *new* target after the old yellow | [C] rare; fixed automatically by the FSM in R6 |
| g (minor) | Flicker holds | n/a | [M] 22 of 538 holds < 8 s (e.g. s23 4 s); a real controller would not show a 3 s yellow for a 4 s takeover |

Pattern (d) (35 s red / 35 s free ring cycling during a stall) is how R was designed to work, not a bug. It is still harmful.

## 2. Takeover switching vs EVP practice

- **[C] bubble `_drive` (`bubble.py:228-257`)**: links green now and not in the target get 3 s `y` (`yellow_state`, `bubble.py:47-50`).
  Then the target is set **directly**. There is **no all-red, no minimum-green check** on the phase being cut, and no
  pedestrian clearance (the net has no pedestrians). Release (`_leave` `bubble.py:259-275` + `settle` `:277-284`) does
  the same: yellow, then `setProgram`+`setPhase(recovery)`, with no all-red.
- **[C] p500 (`control.py:328-362`, `settle_preempt :318-326`)**: the same 3 s yellow, then a jump to the native green phase with a 5 s
  duration that is extended while in range. No all-red and no min-green. MAX_PRESENCE 120 s (`control.py:340`) and no
  request while the ambulance is stalled. **Both arms share the transition code, so the comparison is internally fair**,
  but both are shorter than the city's own transitions.
- **[M] Net programs**: 333 yellows of 3 s, 3 of 4 s and 3 of 5 s. 54 all-red phases of 1-5 s. TLS approach speeds: 392 edges at
  50 km/h, 29 at 40, 1 each at 60 and 80 km/h. ITE yellow (t=1 s, a=3.05 m/s²) is 3.3 s at 50 km/h and 4.6 s at 80 km/h.
  The European RiLSA practice of 3 s at 50 km/h makes the fixed 3 s acceptable on most approaches but short at the 6
  phases where the city uses 4-5 s.
- **[M] SSM toy test** (`redtest/ar.py`, 1 junction, 700+700 veh/h, a forced switch every ~50 s, 2 seeds × ~72 switches):
  over the whole run (every switch in it was forced), crossing-type conflict pairs (SSM types 10-13) were **79+69 = 148
  without all-red vs 59+55 = 114 with 2 s all-red** (≈ 1.0 vs 0.8 per switch); TTC < 1.5 s: 19 vs 14.
  This is directional only. SUMO drivers never run red and SUMO's foe-checking keeps vehicles apart, so SSM **understates**
  clearance risk. **All-red is justified by practice [O], not by this measurement.**
- The skill's "skip clearance if the target is already green" holds in the code (`_drive` returns when no link needs yellow). Good.
- Holds end on verified position: a signal leaves the plan only once the route index has moved past its approach edge,
  i.e. after the box is cleared, as the skill requires. Good.

## 3. device.bluelight and the honest baseline

- **[C] Configuration matches the skill**: `has.bluelight.device` (`scenario.py:277-280`, a vehicle param), `--lateral-resolution 0.8`,
  `--device.bluelight.reactiondist 25`, `mingapfactor 0.5` (`control.py:151-157`). vType `amb`: vClass emergency, speedFactor 1.15,
  speedDev 0 (`scenario.py:264-271`). There is no `jm*` parameter. The `regular` arm (`job.sh:10`) keeps bluelight.
- **[M] Red test** (`redtest/`, 1 signal, ambulance arriving at red; the free run is about 37.5 s):

  | ambulance | trip s | waiting s |
  |---|---|---|
  | plain | 68 | 23 |
  | bluelight (as in all arms) | **39** | **0**: crosses red at near full speed |
  | bluelight + `jmDriveRedSpeed=5.56` | 43 | 0 |
  | plain + `jmDriveAfterRedTime=3` | 68 | 23: no effect, the parameter means "red younger than 3 s" |

- **[M] With a cross stream** (1800 veh/h): the bluelight ambulance crosses red with **PET 0.54 s** against a cross car. With
  `jmDriveRedSpeed=5.56` it is TTC 0.33 s, DRAC 6.77 m/s², and the cross car brakes at 9 m/s². SUMO cross traffic does
  **not** yield to a siren, so slowing the ambulance makes its measured conflict worse. That is a model limitation to state, not a reason to keep full-speed red running.
- **[M] Regular-arm logs** (`out/ns20/regular`): 121 queue samples were taken within 15 m of a red. In 71 there were 1-3 cars ahead
  and in 50 there were more than 3. The ambulance was first in line **0 times**. The regular arm's "signal stopped time" is therefore
  queue-behind-red, which preemption legitimately removes. The panel claim that "regular waits at red like a car" is
  **refuted**, and the 90-125 s saving is not an upper bound for that reason.
- **[M] Collisions** (log warnings, 20 runs each): all 8 warnings involve amb0. regular has 4, p500 2, LSRT 2. The 2 shared
  events are identical in all arms and happen at priority junction 309958157. The 2 extra regular events are both in s29: one at
  priority junction 5549815451 and one at TLS `cluster_12136663376_…` (which fits red running, but I did not confirm the signal
  state). n is too small for any claim. Ambulance red crossings and conflicts should be measured explicitly (R7) rather than
  inferred.
- **Honest baseline [O]**: keep bluelight in every arm. Add a red-crossing speed (`jmDriveRedSpeed≈5.56 m/s`) to the `amb` vType in
  **all** arms as a sensitivity factor, and report ambulance red crossings plus ambulance SSM per arm. Also add the skill's
  third configuration (plain, no preemption) only after decoupling `--lateral-resolution` from bluelight (`control.py:151`).
  Otherwise the plain arm changes every car's lane-change model.

## 4. Idea E (dark standby signals): feasibility and fairness

**Geometry [M]** (compiled net, not intent):
- **247268795** is a **merge**, not a crossing. The 1-lane tertiary_link 465617657 (priority 5, link 0, state `m`) merges into the
  2-lane tertiary 1338976932 (priority 10, links 1-2, `M`), and everything goes to 465617661#0. Request: link 0 response `110`
  (it yields to both major lanes); links 1 and 2 have foe `001`. The ambulance arrives on the minor link (s6, s23). There is no
  signal within 2.5 km upstream.
- **cluster_293900281_3815654738** is a 3-approach crossing with 12 links. Major tertiary -378147699 (priority 10; links 4-6 `M`);
  residential 35784334 and -229580790#0 (priority 3; `m`, except link 8, a right turn, which is `M`). The ambulance goes straight across on
  35784334→229580790#0 (link 9, `m`) in s13/s22/s25/s33, and the reverse in s29.

**Conversion tests [M]** (`netE/`):
1. `netconvert -s net --tls.set A,B` gives TLS programs and link indices 0-2 and 0-11 as above. In dark mode, though, the off-states at
   cluster_2939 are **flipped**: the residential through movements become `O`, the tertiary `o`. Cut-network test (3 approaches, 1 seed):
   major SN loss 1.3 → **71.7 s/veh**, the ambulance's movement 121 → 1.1 s. Plain `--tls.set` is therefore **invalid**.
2. With a node patch `rightOfWay="edgePriority"` (`netE/patch.nod.xml`), the off-states match the original `M`/`m`
   (O on 4, 5, 6, 8; o elsewhere). The diff against the resaved net was checked hunk by hunk: it touches **only** the two
   junctions (their internal lanes, connections, request rows and tlLogic). 247268795's request is identical. At cluster_2939
   the `cont` flags and the response bits of links 5/6 change.
3. Dark-mode equivalence (cut net, 3 seeds, the same flows): the loss of every movement is within ±2 s of the priority junction.
   SSM conflicts were 174/142/192 vs 148/142/178, up to about 18% higher in 2 of 3 seeds, probably from the new `cont=1` internal
   waiting positions. Report this honestly.
4. **The round trip alone is not the identity**: `netconvert -s` without changes alters request rows (51 rows) at **7 junctions**,
   among them TLS `cluster_13158942948_13158942949` on the s4 route, plus about 122 junction shapes (rounding).
5. Activation works in TraCI: `setProgram('off')` at t=0; to activate, `setProgram('0')` and then
   `setRedYellowGreenState`: dark → `y` on conflicting links 3 s → all-red 2 s → ambulance green → `y` 3 s → all-red 2 s →
   `setProgram('off')`. Logged state strings were correct. In the illustrative (oversaturated) cut, the ambulance movement's loss went 457→80 s and the major road's +30 s.
6. **Go/no-go evidence [M]**: edgedata (300 s bins, s6 and s23, t=900-1800) at 247268795: the exit 465617661#0 runs at
   12.8-13.1 m/s with 2-5% occupancy, and the major approach 1338976932 at about 13 m/s with 2-4% occupancy. The ramp
   465617657 sits at 0.1-1.2 m/s with 9-64% occupancy. **The merge gap is the bottleneck, not downstream space.** (The
   `kolona` leader chains run past the junction only because `getLeader` also follows moving leaders, so that classification is not evidence of
   spillback.) The cause is the compiled request: the ramp yields to **both** major lanes (link 0 response `110`), so it needs a
   gap in the combined 2-lane stream. E here needs about 2+2·12+5 ≈ 31 s of major red per activation, but on a lightly
   loaded major road (a few cars per activation). Plausible. At cluster_2939 the evidence is thin (11 stopped samples
   in s29, 3 in s33; s13/s22/s25 had no ≥ 10 s stop samples there); check the exit-edge speed the same way before building.
   **Validity flag [H]**: if the real junction has an acceleration lane, the yield-to-both-lanes is a netconvert artefact
   that creates 32% of LSRT stopped time. Check OSM or aerial imagery. If it is an artefact, fix the net for *all* arms instead of
   building a controller around it.
7. **Selection bias [O]**: the two junctions were picked from the same 20 seeds. Routes are drawn per seed, so set B may
   rarely cross them (7 of 20 set-A routes did). E is an in-sample case study unless set B is checked first.
8. **Integration hazard [C]**: new TLS appear in `net.getTrafficLights()` (`bubble.py:112`) and in `getNextTLS`. Bubble would make them
   window or ring members and drive them (turning E on in non-E arms). `_walk` would stop at them and change rings around
   them, they would become `ahead[0]` in `is_stuck`/S, and the loss decomposition would move hotspot stops into the "signal" bucket.
   Also: `control.py:184-185` `ENDS_AT_SIGNAL` (`getType()=="traffic_light"`) would add TLS_PENALTY to their approaches and
   change live routes; `scenario.py:251` counts signals for the `min_signals` route filter, so a seed's ambulance route could
   change; `control.py:261` `set_normal_signal_cycles` iterates `trafficlight.getIDList()`.

Real-world analogue [O]: MUTCD "Emergency-Vehicle Traffic Control Signals" and emergency-vehicle hybrid beacons (dark or flashing
yellow at rest, steady yellow then steady red when activated) exist, but they are warranted at fire-station driveways.
Placing them at chronic ambulance chokepoints is a hypothetical deployment and must be described as such.

## 5. Other findings

- **Rings cost more than route holds [M]**: ring holds 9555 s against route holds 7431 s (20 runs), and rings are the main suspect for the
  s33 gridlock. The plan has no ring ablation. A depth-0 arm costs only runs.
- **Signals are uncoordinated fixed-time (offset 0) [C]**, so recovery cost and offset drift (TSP skill) are invisible. State it
  as a limitation and do not claim "car cost ≈ 0".
- **Teleports [M]**: 7-76 teleport warnings per LSRT run. The biggest stops end in teleports (r1_claudeB). Item D is needed.
- **SSM is not configured anywhere [C].** `--collision.action warn` is set (`control.py:137`) and junction collisions are logged.

## 6. Verdict per plan item

| Item | Verdict | Why |
|---|---|---|
| 1 P hold safety | **Approve, extended** | bugs a, a', b, c confirmed; add bug e (need bound) and a shared max-presence |
| 2 S takeover sequence | **Approve** | needed for deployability; must cover *every* state change and feed `need()` |
| 3 X honest baseline | **Reject as written, replace** | the premise is false; replace with red-crossing speed + red-crossing/SSM metrics |
| 4 D teleport flag | **Approve** | pre-registered rule, dual reporting |
| 5 E dark standby | **Conditional** | feasible only with edgePriority + one net for all arms + DARK exclusion; plausible at 247268795 (merge-gap bottleneck), unproven at cluster_2939; first settle the net-validity flag |
| 6 H method | **Approve with change** | departure shifts share one traffic draw, so analyse clustered by seed |

VERDICT: APPROVE WITH CHANGES

## 7. Implementation-ready spec for gen 4

Global fairness rules (apply to every item):
- **F1**: one network file for all arms: the rebuilt `e2.net.xml` (edgePriority patch), even for arms without E. Both E signals
  are set to `off` at the first step in every arm. Do not reuse ns20/b3 runs as baselines.
- **F2**: the same `amb` vType, bluelight settings, seeds, departure shifts and demand files in every arm.
- **F3**: the same clearance FSM (R6) and the same max presence (R1) in every preempting arm (p500, bubble3_LSRT+S, bubble4_*).
- **F4**: a `DARK = {"247268795", "cluster_293900281_3815654738"}` set is removed from all signal maps except the E module (R11).
- **F5**: every new behaviour is a fix letter (`bubble4.py`, a subclass of `Bubble3`, as bubble3 does) and switches on alone. Arms:
  `regular`, `p500+S`, `bubble3_LSRT+S`, `bubble4_P` (P = R1-R5 + S), `bubble4_P_d0`, `bubble4_PE`. Sensitivity: `*_rs` (R7).

**R1. Max presence and stall-aware release (P)**
- Change: new `bubble4.py` `Bubble4.gate()`/`step()`. Store `origin` and `since` per hold. Release any hold (ring or route)
  when `now - since >= MAX_PRESENCE` (**120 s**, the same constant p500 uses at `control.py:340`; import it from `bubble.py:26`).
  Then apply a cooldown `HOLD_BLOCK = 60 s` with no re-join of that signal unless the ambulance has moved ≥ 20 m since the release.
  Stall rule (mirrors p500's "no request while stalled", `control.py:335`): while `self.stalled` (cache the result of
  `stall.update()` once per step, because `is_stuck` already calls it), never *create* a new route trigger. Release a route hold whose stop line is
  > 50 m ahead after 30 s of continuous stall, and mark it `route_cool` until the ambulance has driven 20 m.
- Test: 20 set-A seeds, LSRT vs bubble4_P. Pass: 0 holds > 120 s; 0 holds that escape their cap (offline `holds.py`); line stops
  (ambulance stops at a red because of a released hold) ≤ 2 in 20 runs; ambulance time not worse (upper CI bound ≤ +30 s);
  total hold-s lower.
- Fairness: the same 120 s constant and the same stall semantics in p500 and bubble.

**R2. Never make a route signal a ring (bug b)**
- Change: `DynamicBubble.plan()` (`bubble.py:183`): compute `route_tls = {tls_of_edge[e] for e in route[index:] if e in tls_of_edge}`
  once per call, and `continue` when `hit[0] in route_tls`. Leave passed route signals (behind the ambulance) eligible as rings.
- Test: offline `bugb.py` must give 0 exposures in 20/20 routes at depths 1-3; online `bugb_rt.py` must give 0 s of red before a trigger.
- Fairness: none needed (bubble-only correctness).

**R3. Promotion as a fresh route hold (bug a, defensive after R2)**
- Change: in `step()`, if an active signal's plan ring changes from ≥ 1 to 0, set `since=now`, `origin=0`, and do not put it in
  `ring_blocked`. If it changes from 0 to ≥ 1 (should not happen after R2), release it.
- Test: `buga.py`-style unit test on `gate()`; a promoted signal is capped at 120 s from promotion, not from join.

**R4. Un-join escalation joins (bug c)**
- Change: keep `self.joined_by_level: set`. Add the signal to it when `level > 0` and `eta > need(cars)` at join time. In `escalate()`
  (bubble3 override), when the level drops to 0, drop those signals from `joined` (they re-trigger normally later).
- Test: replay s23 (seed 23) with bubble4_P; joinedS_1839677183 hold ≤ 60 s; 0 holds that started under escalation and
  last > 60 s after the level reset.

**R5. Bounded, local `need()` (bug e, new)**
- Change: `Bubble4.eta_and_queue()`: count halting cars only on the lanes of the **approach edge(s) of that signal and the
  route edges since the previous route signal** (the cars this signal must discharge), not the whole path. In `need()` return
  `min(max(base, MIN_NEED), NEED_CAP)` with `NEED_CAP = 40 s`. With R6 latency, `base = remaining_min_green + YELLOW_i +
  ALLRED_i + STARTUP + HEADWAY·k + MARGIN`. Keep E's slow-ambulance ETA only for the first route signal.
- Test: 20 seeds; pass if no trigger at ETA > 45 s, mean ambulance time not worse (CI upper ≤ +30 s), route hold-s down.
  Report the trigger-ETA histogram before/after.
- Fairness: p500 has a distance trigger of 500 m ≈ 31 s at 16 m/s; NEED_CAP 40 s keeps bubble's lead in the same range. Report it.

**R6. Shared clearance FSM (S), for all preempting arms and E**
- Change: new module `centar/clearance.py` with `class Transition` per signal, states `HOLD_MIN → YELLOW → ALLRED → TARGET`.
  Use it in `bubble.py` `_drive` (every target change, ring changes included), `_leave`/`settle` (release to the recovery phase),
  `control.py` `preempt`/`settle_preempt`, and the E module.
  - `MIN_GREEN_PREEMPT = 5 s`: if a link that must turn yellow has been green < 5 s, wait until it reaches 5 s. Track the
    green onset **per link inside the FSM**, updated every step from `getRedYellowGreenState`. `getSpentDuration` resets on every
    `setRedYellowGreenState`, so it is wrong once TraCI has touched the signal.
  - `YELLOW_i = max(3 s, native yellow of that tls)`: take the longest `y` phase in the tls's own program (4-5 s at 6 phases).
  - `ALLRED_i = max(1 s, native all-red of that tls, 2 s default)`: every link `r`.
  - Skip all three when no link needs to change from green to red (target already green), as the skill requires.
  - `MIN_HOLD = 8 s`: a takeover once started shows its target ≥ 8 s (removes the 22 flicker holds), unless it is
    released by max presence.
  - Log every transition `(t, tls, fsm_state, state_string)` to `transitions.csv`.
- Test: offline verifier over `transitions.csv` for all arms: (1) every YELLOW lasts ≥ `YELLOW_i`; (2) an ALLRED with 0 `G/g`
  chars lasts ≥ `ALLRED_i` between any green→red and a red→green of conflicting links (conflicts from the net's
  request `foes` bits); (3) 0 cut greens < 5 s. Then rerun p500 and LSRT with S: report the ambulance time change (the cost of
  realism) and whether bubble's later takeover still works.
- Fairness: the same module and constants in every preempting arm. `need()` (R5) includes the latency so bubble is not
  penalised for joining just in time.

**R7. Honest red crossing (replaces X)**
- Change: (a) `scenario.py:264-271` add `jmDriveRedSpeed` to the `amb` vType through a new `--amb-red-speed` option (default unset = current
  behaviour); the sensitivity arms `*_rs` use 5.56 m/s **in all arms**. (b) `control.py` main loop: each step, store the last
  `(state, dist, speed)` per TLS from `getNextTLS(AMB)`. When a TLS drops off the list (it was passed) and its last state was `r`/`R`
  with `dist ≤ speed·Δt + 5 m`, log one `red_crossing` (`y` crossings in a separate column) to `signals.csv`. A plain
  "dist < 2 m" test misses most crossings at about 16 m/s with 1 s steps.
  (c) give amb0 alone an SSM device: `--device.ssm.explicit amb0` is cheap. (d) decouple `--lateral-resolution 0.8`
  (`control.py:151`) from `--ambulance-model` so a `plain` arm keeps the same lane model for cars; then add `regular_plain`
  for the skill's 3-config split (plain / bluelight / bluelight + preemption).
- Test: toy check (`redtest/`) for 43 s vs 39 s; in Skopje, compare red crossings and ambulance conflicts per arm (expect
  regular ≫ p500 ≈ bubble). Report the SUMO limitation that cross traffic does not yield to the siren.
- Fairness: the same vType in every arm, never only in regular.

**R8. Teleport / deadlock flag (D)**
- Change: `control.py`: subscribe to `traci.simulation.getStartingTeleportIDList()` each step and store `(t, veh, lane)`. Offline
  rule, pre-registered in `docs/PREREG.md` before any gen-4 run: an ambulance stop event is "teleport-resolved" if it ends within 15 s
  of a teleport whose lane is within 300 m (route distance) ahead of the ambulance. Report every metric twice (all trips /
  excluding teleport-resolved), and run a `--time-to-teleport` 300 vs 600 sensitivity on 5 seeds.
- Test: relabel the existing 20 LSRT runs offline first. s23 and s30 must be flagged; nothing else must change.

**R9. SSM safety measurement for takeovers**
- Change: all arms add `--device.ssm.probability 1 --device.ssm.deterministic --device.ssm.measures "TTC DRAC PET"
  --device.ssm.thresholds "1.5 3.4 1.0" --device.ssm.range 50 --device.ssm.extratime 5 --device.ssm.write-positions
  --device.ssm.filter-edges.input-file tls_edges.txt` (approach and internal edges of all 123 TLS + the 2 DARK junctions,
  generated once by sumolib), and `--device.ssm.file <out>/ssm.xml`. Do not put `device.ssm.file` in a vType.
- Analysis: join conflicts to `transitions.csv`. Count crossing conflicts (types 10-17) and rear-end conflicts (2, 3, 18) with
  TTC < 1.5 s or PET < 1.0 s within [switch, switch+10 s] at the switching signal, per arm, per 100 takeovers. Exclude type-111
  records with TTC/PET 0 or NA on collinear opposing pairs (artefact).
- Test: a 1-seed pilot to measure the runtime overhead first; if > +50 %, cut the filter to the ambulance's route signals ±1 ring.
- Fairness: the same device settings in every arm, deterministic equipping (common random numbers).

**R10. Ring ablation**
- Change: arm `bubble4_P_d0` = bubble4_P with `--bubble-depth 0` (supported, `bubble.py:105`).
- Test: paired against bubble4_P: ambulance time (CI), ring hold-s (→ 0), cross-street p95 wait, teleports.

**R11. E dark standby (conditional, a case study)**
- Gate before building: (0) settle the validity flag at 247268795. If the real junction has an acceleration lane or the
  ramp does not yield to lane 1, fix the net for all arms and drop E there. (1) run scenario route selection offline for set-B
  seeds 34-69 (on the rebuilt net, with DARK counted as unsignalised) and count routes that cross each DARK junction.
  (2) Build E only at a junction where, during the ambulance's stops, the exit edge mean speed is > 5 m/s (edgedata, or
  per-second in a diagnostic re-run), i.e. the junction gap and not downstream space is the bottleneck. On current evidence
  247268795 passes this criterion; cluster_2939 is untested.
- Net: `netconvert -s newskopje.net.xml -n patch.nod.xml -o newskopje_e.net.xml` with
  `<node id="..." type="traffic_light" rightOfWay="edgePriority"/>` for both. Commit the patch and a check script that asserts:
  (a) off-state `O`/`o` equals the original `M`/`m` per link; (b) the diff against a plain resave touches only the 2 junctions.
- Code: new `centar/dark.py` `DarkSignals(tls_ids)`. At step 1 call `setProgram(tls,'off')` (all arms). Activate when the
  ambulance's route crosses the junction, ETA ≤ `need` (R5 formula with k = halting cars ahead on its approach), **and the exit
  edge mean speed > 5 m/s** (downstream-space check). Sequence through R6: dark → `y` on conflicting links (`YELLOW 3 s`) → all-red
  2 s → ambulance-approach links `G`, others `r` → hold until the ambulance has left (`getNextTLS` no longer lists it), max
  `E_MAX = 45 s` → `y` 3 s → all-red 2 s → `setProgram('off')`. Cooldown 120 s.
  Strip DARK from: `DynamicBubble.__init__` maps (`bubble.py:112-119`), p500 (`control.py:337` loop), `is_stuck`,
  `ENDS_AT_SIGNAL` (`control.py:184-185`, TLS_PENALTY routing), the `min_signals` route filter (`scenario.py:251`),
  `set_normal_signal_cycles` (`control.py:261`), and every analysis script that classifies junctions by type (keep them
  unsignalised). Before the first run, grep `traffic_light|getTrafficLights|trafficlight.getIDList` across `centar/` and the
  analysis scripts, and add a unit test that the gen-3 ambulance route of every set-A seed is unchanged on the rebuilt net.
- Test: bubble4_P vs bubble4_PE on the seeds whose routes cross (set A dev, set B test). Metric: ambulance delay at the junction per
  activation, plus major-road delay per activation, plus SSM at the junction. Pass: ≥ 50% cut in ambulance stop-s at activations;
  major-road vehicle-delay per activation reported; no collision or teleport increase. Report it as a labelled case study.
- Fairness: F1 + F4. In arms without E the junctions stay dark for the whole run, so their behaviour is the priority junction
  (verified within ±2 s in the cut test; report the SSM difference).

**R12. Method (H)**
- Departure shifts 0-135 s (15 s steps) × seeds. **Analyse clustered by seed**: average within seed, then paired t-test or
  bootstrap over seeds (or a mixed model with a seed random effect). Never treat about 200 runs as independent.
- Common random numbers: the same demand file and SUMO seed per (seed, shift) across arms; deterministic device equipping.
- Set A (current 20) = development; set B (34-69) = test, run once, after `docs/PREREG.md` (primary metric: paired ambulance
  trip time; secondaries: stopped time excluding teleport-resolved events, red crossings, takeover conflicts, cross-street p95 and max wait per
  held signal, hold count/length, arrived cars in window, network delay 30 min after arrival).
- Power: with sd ≈ 87 s between seeds, n = 36 detects about 40 s at 80 % power. Say so before running, and judge E per activation, not
  by the trip mean.

**R13. Reporting (TMC metrics)**
- Per arm: holds by type (route/ring), worst-case and p95 cross-street wait per held signal, hold length distribution,
  clearance verifier pass rate, red crossings, ambulance conflicts, takeover conflicts per 100 switches, teleport-resolved
  stops, and the 3-config decomposition (plain / bluelight / bluelight + preemption).
