# Review of the dynamic bubble controller (centar/bubble.py) and its comparison with fixed preemption

Date 2026-12-18. Read-only review; nothing was run. Items marked [uncertain] depend on SUMO internals I did not verify in the SUMO source.

## Summary verdict
1. The bubble is a sound, defensible research idea (route signals plus one ring of neighbours, queue-triggered). Its core logic (corridor walk, link scoring, ring computation) is mostly correct.
2. The signal-switching layer is the weak part: yellow handling has holes (existing yellow treated as served, target flip during yellow, release with no yellow). These are the most likely cause of vehicle collisions at signals.
3. The same applies to fixed preempt(): it uses setPhase with no yellow at all, so both arms are unsafe in different ways, and the arms are not equal in how they hand the signal back.
4. "Lookahead 3" is almost inert: with short queues the trigger is about min(120 m, 7 s x speed), so only the nearest signal is taken over.
5. Release restarts the full green of the corridor phase, which taxes side streets after the ambulance has passed. This is not measured by signals.csv, and no test covers DynamicBubble itself (only four pure helpers).

## Ranked findings

| # | Sev | Where | Finding |
|---|-----|-------|---------|
| 1 | High | bubble.py:196-208 | Takeover during the program's own yellow skips the 3 s yellow (conflicting green at once). |
| 2 | High | bubble.py:195,197-201 | Target recomputed every step; if it changes during the yellow wait, links that were still green go straight to red (no yellow) and new greens start. |
| 3 | High | bubble.py:158-169 | Release has no yellow; overlap-based setPhase can jump to a phase green for links that were red. Phase restarts with full duration. |
| 4 | High | control.py ~289-303 | Fixed preempt() uses setPhase with no yellow and no clearance, repeated every step; unsafe and faster than the bubble (unfair, and crash-prone). |
| 5 | Med | bubble.py:110 | Trigger almost always = 120 m rule; lookahead 3 rarely matters. |
| 6 | Med | bubble.py:158-169 | After the ambulance passes, the corridor phase restarts at full length; side streets pay extra. Fixed arm gives only 5 s. |
| 7 | Med | bubble.py:104-111,176 | No hysteresis: ring-1 membership and target phase flip with queue counts; each flip = release + restart or a new yellow cycle. |
| 8 | Med | bubble.py:196-208 | If the target phase is already showing at takeover nothing is set; the original program timer keeps running and can show yellow for the ambulance. |
| 9 | Med | bubble.py:104-111 | Queue estimate: whole edge (all lanes), includes cars behind the ambulance, summed over signals, speed = lane limit. |
| 10 | Med | bubble.py:137-153 | Ring neighbours only through edges that end directly at a signal; unsignalised junctions break the chain. |
| 11 | Low | bubble.py:83-93,104 | Repeated junction on route / clustered TLS: double counting, both links scored 1000. |
| 12 | Low | control.py:113-117 | TLS_PENALTY 15 s only in no-preempt arms: confound in the live-route test. |
| 13 | Low | bubble.py:33-39 | 'g' and 'G' scored the same; ambulance link may only be permissive 'g'. |

## Details

### 1. Existing yellow treated as served (bubble.py:196-208)
`yellow = yellow_state(current, target); if yellow != current: ... else: set target`. When the program is already in a yellow phase, e.g. current "yyrr", target "rrGG": yellow_state returns "yyrr" (yellow chars are kept) which equals current, so the code sets "rrGG" immediately. The yellow that was meant to clear the intersection is cut at whatever second it was in.
Failure: takeover at the first step of a 3 s program yellow, cross traffic gets green with cars still in the junction, collision.
Fix: track when each link entered yellow (or just always run a full YELLOW timer from takeover, set `entry["yellow_until"]=now+YELLOW` whenever any link is currently 'y' or ends green) before switching.

### 2. Target flips during the yellow wait (bubble.py:195, 197-201)
Target is recomputed every step from queue counts. During the wait the state is "yellow of old target". At yellow end the code sets the latest target. Links green in the old target but not in the new one (they were left green in the yellow state) go green to red with no yellow.
Fix: freeze target while yellow_until is set, or compute yellow_state again against the new target and restart the timer. Also add hysteresis (see 7).

### 3. Release without yellow, phase restart (bubble.py:158-169)
`setProgram` then `setPhase(argmax overlap)`. The author notes "no yellow on the way back". Overlap counts matching characters, including r==r, so it can pick a phase unrelated to what is shown if the state is a custom yellow state. [uncertain] SUMO setPhase with default duration restarts the phase at its full length (I believe duration -1 means the phase's own duration).
Failure: release while state is the mid-yellow custom state, phase picked is a green for links that are red now.
Fix: on release pick the phase that equals current if it exists; else if corridor green is showing, setPhase to the program's yellow phase that follows it (natural transition) with a short duration so side streets start sooner; only then resume the program.

### 4. Fixed preempt() is not comparable to the bubble (control.py ~289-303)
- `setPhase(ph)` to the green phase for the link immediately, with no yellow, every step while the signal is within d. Cross traffic is cut to red in one step.
- `green_phase()` uses `getAllProgramLogics(tls)[0]` (first logic, not necessarily the active program) and the first phase with 'G' or 'g' on the link (it can pick a phase that is only permissive 'g').
- If the state is yellow it switches back to green (reverses a clearance).
- Every signal within d is handled, so p500 acts as a multi-signal distance corridor, p050 as a single-signal switch.
- Hold: 5 s renewed every step; no explicit release, the program continues from ph+1, which is a natural yellow exit (this is actually the better exit than the bubble has).
Consequence for the thesis: bubble pays 3 s yellow before green, fixed pays 0 s. This favours fixed preempt in time and penalises it in safety. State this, or give both the same yellow routine. Best fix: factor one function `serve_green(tls, link)` (yellow wait, target, release) used by both arms.

### 5. Trigger and why lookahead 3 rarely matters (see section 4 below)

### 6. Side-street tax after passing (bubble.py:158-169)
The ambulance passes the stop line, getNextTLS drops the signal, `tls not in scores` triggers release at once, and the release restarts the corridor green phase (same phase has max overlap). Side streets already waited the hold time and now wait a further full green.
Fix: release into the next yellow phase. Measure it (section 5).

### 7. No hysteresis
Ring-1 membership depends on halting counts (lines 104-111). Halting count drops when green is given, so the condition can go false at 150 m and return true at 120 m: release (phase restart), then retake (yellow cycle). The same signal can be released and retaken several times per approach. Note the release at line 176 does not distinguish "passed" from "condition false".
Fix: once ring-1 for a signal, stay ring-1 until the ambulance passes it (latch), unless the route changes.

### 8. Takeover when target already showing (bubble.py:202-208)
If current == target at takeover no setRedYellowGreenState is called, so the program is not frozen. The program timer can end the green on the next step, the control sees the program yellow ("yyrr"), and by finding 1 sets green again at once. Net: one step of yellow on the corridor with the ambulance approaching, plus cross-street yellow flicker. Fix: always freeze (set the state or a long setPhaseDuration) on takeover.

### 9. Queue and ETA estimate (bubble.py:99-111)
- `getLastStepHaltingNumber(edge)` counts all lanes, including turn-only lanes not leading to the ambulance's link, and cars behind the ambulance on its own edge, and the ambulance itself when stopped. Over-counts.
- Counts are summed over corridor edges up to each signal; discharge at signals 1 and 2 happens in parallel when both are held, so the sum overstates for signal 2/3 (more triggers, not fewer).
- Halting = speed < 0.1 m/s; cars creeping in a queue are not counted. Under-counts moving queues.
- `speed = getAllowedSpeed(amb)` of the current lane; downstream lanes may have other limits and the ambulance accelerates from rest. [uncertain] whether getAllowedSpeed includes the vehicle speedFactor 1.15.
- STARTUP/HEADWAY (2 s/2 s) are fixed constants; a mixed queue with trucks differs. Fine as a model, note it in the thesis.
Fix: count only lanes whose links connect to the ambulance's route (use links_from with out_lane edge = next route edge), exclude the ambulance's own edge behind its position, use max not sum, and use per-lane downstream speed for the ETA.

### 10. Ring adjacency (bubble.py:137-153)
Neighbours are reached only via `links_from[exit_edge]`, i.e. exit edges that end at a signal. If the exit edge goes into an unsignalised junction and the signal is one edge further, it is missed. "Only signals" for the 3-deep route count is handled by getNextTLS; for rings the adjacency is edge-based. Also the ring counts one ring only by default (depth=1), so "see all junctions connected to it" holds only for signalised direct neighbours. Fix: BFS over edges, skipping unsignalised junctions up to a distance cap (e.g. 300 m).

### 11. Repeated junction / cluster
If the route passes the same TLS twice, `upcoming` has two entries with different link indices; each gets +1000 on a different link, best_phase picks the phase with the larger sum, which may serve only one of them. For clustered/joined TLS two consecutive route edges can both end at the same TLS id and `signals_seen` (line 91) counts twice, truncating the corridor. Rare on Skopje, but test it.

### 12. TLS_PENALTY (control.py:113-117)
`TLS_PENALTY = 0 if PREEMPT else 15`. In `regular_live` the route cost includes 15 s per signal, in `preempt_live`/`bubble_live` it does not. In the live test the arms therefore differ in route choice as well as signal control. In the main test (`--sumo-route`) the route is fixed (OWN_ROUTE False, no setRoute call; ambulance has rerouting device false in the route file, scenario.py ~283), so the main test is clean on this point. Describe the live test as "routing + signal control jointly", or pass --traffic-light-penalty explicitly in all live arms.

### 13. g versus G
best_phase treats 'g' (permissive, yields) as 'G'. A phase where the ambulance link is 'g' can win ties. Bluelight vehicles pass anyway, but cars may block it. Prefer 'G' for the ambulance link: score 1000 for 'G', 500 for 'g'.

### Other checks (no bug found)
- corridor walk (bubble.py:78-93): correct for simple routes; exit edge appended before the break; route index start OK. After setRoute in live mode the index restarts at the current edge (fine).
- links_from / links_into mapping: consistent, uses lane id rsplit("_",1), correct for ids with underscores.
- MAX_HOLD / cooldown logic (173-180): correct. Route signals are exempt from MAX_HOLD and from cooldown (`tls in ring1`), by design. Ring tls in ring1 later bypass cooldown. A stuck ambulance holds route signals indefinitely (acceptable but record it).
- yellow_state: handles G/g to y; ignores 'u','o','O' states.
- setProgram after setRedYellowGreenState: [uncertain] I believe setRedYellowGreenState moves the TLS to an "online" program; entry["program"] is read at takeover before that, so restoring is right. If some other code ever took over first, getProgram would return "online" and `next(...)` would raise StopIteration.
- Per-step cost: many TraCI calls (halting per link every step for rings); slow but not wrong.
- The SUMO 1.28 segfault with --car-rerouting is not obviously related to the bubble (PLAN says 30 % of runs with car rerouting). Vehicle collisions are probably from findings 1-4. [uncertain which one the user observed.]

## 2. Fairness of the comparison
- Same: SUMO route (main test), siren args, seeds, bluelight, end time, no force_cycle (job.sh does not pass it). Good.
- Different beyond control: yellow handling (finding 4), release behaviour (6), multi-signal distance handling (p500), logic[0] vs active program, TLS_PENALTY in the live test (12).
- `--preempt-distance` does trigger on distance to the stop line (getNextTLS dist, `dist > PREEMPT_DISTANCE: continue`), which is what the sweep expects. Bubble ignores --preempt-distance (its own 120 m rule), so `bubble` is effectively `p120 plus queue ETA plus rings plus holds`.
- bubble vs regular: with --sumo-route the route is fixed in all arms.
- Recommendation: report the bubble as an increment over the best pNNN arm, not only over regular, and give both arms the same switch routine.

## 3. Comparison with real-world practice and literature (from docs/research/real-world.md, papers.md)
Match:
- Route-based, multi-signal green sequences (Finland, Queensland, corridor papers).
- Queue-aware lead time: Queensland "green before arrival so queues clear", Opticom GPS "standing queue extension". Defensible, but the notes call it research-level, not standard.
- Hold until passed, with timeouts (Opticom hold/lost-signal timers); here MAX_HOLD 60 s for outer rings.
Deviate:
- Trigger: real systems use ETA <= programmed time of arrival per approach with a minimum preempt point (Opticom: example 30 s / 820 ft). The bubble uses 120 m or queue-time; that is a fixed distance for empty queues.
- Transition/recovery: real controllers run an exit strategy (min green, pedestrian clearance, return to coordination). The bubble restarts a phase (finding 6) and has no recovery logic. Notes say no quantified recovery data exists, so measuring it is a contribution.
- Neighbour rings: the notes found no peer-reviewed bubble definition; novelty must be claimed carefully ("to my knowledge"). Cross-street control exists only in patents.
- Perfect information: exact position, per-edge halting counts, instant control, no detection latency or error. A reviewer will say real queue detection is noisy.
- Conflicting emergency vehicles and pedestrian phases are not handled.
- Evidence base: much of the research notes is [secondary]; do not quote distances as standards.
What a reviewer would criticise: unequal yellow handling between arms; single scenario/seed count; bluelight passes red anyway, so the benefit measured is queue clearing, not red running (state this); no side-street cost in results; the 3-ahead claim when only 1 signal is typically active.

## 4. Why lookahead 3 rarely matters and trigger options
Code: line 110 `distance <= 120 or distance/speed <= queue_seconds(queue_ahead)+5`. With no queue: 7 s x 14 m/s is about 98 m, below 120 m. So the empty-road trigger is 120 m, and the next route signal only. Signals 2 and 3 (400 m or more away) qualify only if the cumulative queue is about 10 cars or more (29 s). `lookahead` therefore only (a) slices getNextTLS and (b) sets how far the corridor/ring geometry extends. It is not the number of signals held.
Options:
- A. All-3-at-once: set `wanted_ring1 = all upcoming` (remove the condition). Change: delete the `if` at line 110. Simple; max side-street cost.
- B. Time window N s: `distance/speed <= N` for each signal (N 20-30 s); with N, the effective distance scales with speed. One-line change at line 110: replace the second term by `N`. Sweep N like the distance sweep.
- C. Per-signal ETA like Opticom/Queensland: `eta = distance/speed; lead = queue_seconds(queue_at_that_signal)+MARGIN; trigger if eta <= lead + N_min`, with queue_at_that_signal only the lanes feeding the ambulance link (finding 9, not cumulative). Add a minimum preempt (e.g. 100 m). This is the realistic one and matches the sweep (distance becomes a minimum).
- D. Keep current trigger as "needs-based" and add arms A/B/C to the experiment; keep a latch (finding 7) in all.

## 5. Metrics and logging gaps
signals.csv holds (time, tls, controller, event, seconds): start, release, release_max with hold seconds (fixed arm: extend/switch with 5). Not enough.
Add:
- Per signal: time the ambulance crosses the stop line, signal state character for its link at that moment, and its wait at that signal (green-on-arrival rate).
- For every signal touched: halting count per approach (corridor vs cross-street) every 5 s from 60 s before start to 300 s after release; saved to a CSV. Side-street delay = extra waiting time of cars on non-corridor approaches vs the same window in the regular arm with the same seed (paired).
- Recovery time: first time after release when the cross-street queue and the corridor queue return to within X % of the pre-start median (60 s window); report per signal and network (summary.xml waiting time back to the regular arm's level).
- Phase log: forced state string, number of yellow cycles, target flips per signal (to quantify flapping), time in yellow.
- Safety: collisions count and emergency-braking events per arm (--collision.output, --emergencybrake-output), per-signal location, and whether the ambulance is involved.
- Global: mean/total waiting time and teleports from tripinfo/stats for all cars, not just the ambulance; edgedata currently uses 300 s bins, which are too coarse for a 60 s hold; use 30-60 s bins on bubble-touched edges.
- Metadata: arm parameters (d, lookahead, depth, N) in a run manifest.

## 6. Test gaps (tests/test_bubble.py)
Tests cover only yellow_state, best_phase, queue_seconds, predicted_seconds. Missing:
- yellow_state with a current already containing 'y' (finding 1), with different-length strings (zip truncates silently), with 'u' 'o'.
- best_phase: 'g' vs 'G' ties, phases with partial yellow, all-yellow program, empty scores.
- DynamicBubble with a fake traci (monkeypatch module): _corridor with repeated TLS and clustered TLS, wanted-trigger boundaries (120 m, ETA vs queue), ring computation (exits, feeders, `used` skipping, decay factor, depth 0 and 2), MAX_HOLD then cooldown, release when the ambulance passes, release picks the right phase, target flip during yellow, takeover while target already showing.
- predicted_seconds with lookahead beyond route length, free_seconds = 0.
- ValueError for lookahead < 1 / depth < 0.
- An integration test on a tiny netgenerate grid (2x2 or 3x1 signals, a handful of cars): run 300 steps, assert zero collisions, ambulance link green when it crosses each signal, all TLS back to the original program at the end, and the bubble with lookahead 1 and depth 0 equals the fixed arm at 120 m in ambulance time within tolerance.
