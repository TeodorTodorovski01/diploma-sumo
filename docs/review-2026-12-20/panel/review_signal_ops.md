# Review: bubble3 ambulance signal priority, from a signal operations point of view

Reviewer role: senior traffic signal operations engineer. I have run a city traffic management centre (TMC) and deployed emergency vehicle preemption (EVP).
Scope: CONTEXT.md, BRIEF.md, SYNTHESIS.md, findings_loss/unsignal, BUBBLE2/3-SPEC, `bubble.py` / `control.py`, the network signal programs, and `arm_medians.csv`.
Facts marked **[checked]** were verified in the files. Text marked *(opinion)* is my professional judgement.

## 1. Would a city deploy this controller?

Not in its current form. The idea behind it is sound and close to what newer systems do: take over just in time, based on the ambulance's arrival time, and keep the queue in mind. But a TMC would stop it at design review for five reasons. Most of them are gaps in the model, not flaws in the idea.

1. **There are no pedestrians.** **[checked]** The network has 0 `crossing` and 0 `walkingarea` elements. Real preemption can never cut a pedestrian clearance (flashing green / clearance) interval. On wide Skopje arterials that interval can be 10-20 s. Without it, the 20 s takeover floor (T) and the "bubble joins later than p500" result look better than they would on a real street. This is the biggest gap between the simulation and a deployable system.
2. **The transitions skip safety intervals.** **[checked]** `yellow_state()` gives 3 s of yellow and then jumps straight to the target state. There is no all-red and no minimum-green check. The network's own programs include 1 s all-red phases (54 all-red phase entries). So the preemption transition is *shorter than the city's own normal transition*. A TMC will not accept that. Both p500 and bubble use the same transition code, so the comparison between arms stays fair. What suffers is absolute realism.
3. **Recovery and coordination are not modelled.** **[checked]** All 123 signals are fixed-time netconvert programs: `offset="0"` everywhere, cycles of 62-84 s, no detectors, no actuation. So there is no coordination for preemption to break. "Car cost ≈ 0" is partly a result of that. `recovery_phase()` is a sensible heuristic for which phase to resume (serve the movements with the longest queues first). It is not a transition back into coordination. Field and hardware-in-the-loop (HIL) work finds recovery takes 2-3 cycles, and that the best exit strategy depends on traffic volume (Obenberger & Collura, TRR 1748, 2001; Obenberger 2007 dissertation, https://vtechworks.lib.vt.edu/items/b18b1b83-bfe0-4e2e-a0cb-fac56bcb78b0 ; VTRC 08-CR9, https://vtrc.virginia.gov/reports/all-reports/08-cr9 ; FHWA Signal Timing Manual ch. 9, https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm). Bubble3 holds about 885 signal-seconds per run, including ring junctions off the route. That cost falls exactly where the model is blind.
4. **Only one emergency vehicle is simulated.** **[checked]** There is only `amb0`. A real system needs rules for two vehicles approaching the same junction from conflicting directions (first come first served, or by priority class) and for fire and police vehicles. Ring holds make this harder: one ambulance's ring red can be another ambulance's route.
5. **Failure safety.** p500 has `MAX_PRESENCE = 120 s` **[checked]**. In bubble3, only ring holds are capped (R, 35 s). Route holds have no watchdog **[checked: no cap in bubble2/3]**, and the ring→route promotion bug produced two holds of about 360 s. A preemption that never releases is the failure TMC operators fear most: it is what produces citizen calls and gridlock. Every real system has a hard maximum-presence timer, plus a fallback when communication is lost ("no update for N s → release").

**Cost** *(opinion)*: bubble needs central, network-aware control with a live position feed from the ambulance and access to the controller at each junction. If Skopje's signals are already connected to a central TMC (verify with the city), the software is cheap. The expensive parts are controller firmware or interfaces, communications to every cabinet, and safety certification. p500 can be done with off-the-shelf GPS or radio preemption units fitted locally at each junction. With equal ambulance time, procurement will pick p500 unless bubble shows a clear side benefit.

**On "bubble holds less than p500"**: median `hold_s` is 925 for bubble3_LSRT and 1295 for p500 **[checked]**. But 514 s of bubble's holds are ring holds: forced reds on cross streets at signals the ambulance never passes. Operators will see those as more disruptive per second than route holds. Show the split, and the worst-case cross-street wait at each held signal, before claiming any advantage.

## 2. Is the comparison fair and realistic?

- **The p500 baseline is appropriate.** A 500 m trigger is at the long end of real-world practice. Most GPS systems trigger on ETA (about 15-30 s) rather than a fixed distance. It is a strong, honest opponent. The tie (−1 s, CI [−39, +32]) is the true result. Report it as "matches state-of-practice with less forced red at route junctions", not as a win.
- **The missing piece is a realistic "regular" arm.** **[checked]** No `jmDriveAfterRedTime` or `jmDriveRedSpeed` is set, so the "regular" ambulance waits at red like a car. A real ambulance on lights and siren slows, checks, and proceeds through red. That inflates regular's 78 s/run stopped at signals and the headline 90-125 s saving. Add a regular arm where the ambulance proceeds after a short stop: set `jmDriveAfterRedTime ≈ 3-5 s` and `jmDriveRedSpeed ≈ 3-5 m/s` in the vType XML. TraCI-side setting was reported not to work in 2025: https://www.eclipse.org/lists/sumo-user/msg14920.html. Preemption still matters in that arm, because an ambulance stuck in a queue cannot run the red. Without this arm, the saving over regular is an upper bound.
- **Calibration against field numbers.** The model saves about 104 s of signal-approach loss over about 8.4 signals per trip, so **about 12 s per signal**. Field numbers:
  - San José, about 5-7 s per intersection after controls (city analysis, https://sanjoseca.gov/home/showpublisheddocument/50299/637146099708000000).
  - Houston, 16-23% EV travel-time reduction (secondary, https://www.itskrs.its.dot.gov/2002-b00227).
  - Fairfax US-1, 30-45 s per intersection (secondary).
  - Route 7 VA: other traffic +1.6% travel time on coordinated signals (FHWA-RD-99-070, https://rosap.ntl.bts.gov/view/dot/35851).

  12 s per signal sits inside the field range, at the upper side of the better-documented figures. That fits a baseline that never runs red.
- **Ambulance at 1.15× the limit.** Reasonable. Hunt et al. (1995) found lights and siren saved only 43.5 s per urban transport on average (Ann Emerg Med 25(4), https://swov.nl/en/publicatie/ambulance-transport-time-lights-and-siren-faster-without). 65 km/h (1.3×) is plausible on Skopje boulevards, but *(opinion)* it is a sensitivity case, it must apply to every arm, and trigger lead times must scale with it.
- **Rescue lane at 25 m.** Conservative. The thesis's own research note puts in-car siren audibility at roughly 30-100 m (secondary sources, docs/research/real-world.md §8). The 25 m figure comes from SUMO's stability limits, not from driver behaviour. State that plainly; it probably understates corridor formation.
- **Demand ×1.9 for 1 h.** Peak-hour stress testing is right, but ×1.9 plus teleport-resolved gridlock (two 339 s stops) puts part of the tail in a regime real Skopje does not hold for long. Report results at ×1.0, ×1.5 and ×1.9, and report teleport-resolved events separately. One hour is too short to see recovery. Keep running 15-30 min after the ambulance passes, and measure network delay in that period.

## 3. Top 5 ideas for generation 4 (ranked)

1. **Make it deployable-safe first: pedestrian clearance, all-red, minimum green, and a hard watchdog for every hold.** Practical value: without these, no TMC will deploy it, and they are the test of whether bubble's later takeover still works once switching takes longer.
   - Model it as a takeover state machine: current green → finish minimum green (5 s) → finish pedestrian clearance (add crossings with netconvert `--crossings.guess`, or a fixed 8-15 s timer if pedestrians are too expensive) → yellow 3 s → all-red 1-2 s → target.
   - Apply the same state machine to p500, and compute `need` from it.
   - Add a 90-120 s max presence on every hold, and release when the ambulance position goes stale (simulate packet loss).
   - Fix the ring→route cap escape here.
2. **Queue flush with downstream-space check** (under vote: strongly support). This is standard practice; "queue clearance" is already part of preemption design. In all 6 spillback events the signal was already held. Most likely the held phase did not feed the blocked exit, or the exit downstream was full.
   - Lead = startup + n × headway, counting cars between the ambulance and the stop line *and* on the exit link.
   - Hold the downstream signal green first ("clear the exit before you open the entry").
   - Log phase and queue every second for seeds 23 and 30 before tuning anything.
3. **Gating (perimeter control) upstream of unsignalised bottlenecks** (under vote: support, this is the most promising new idea). Yield queues are 49 s/run, the biggest bucket. You cannot signal a priority junction, but you *can* stop feeding its major road. When the ambulance's route crosses or merges at a `priority` junction, the controller looks up the nearest signals feeding the major-road flow (up to 300-500 m away). It shortens their green, or holds red, for the 20-40 s window around the ambulance's ETA, so that gaps form when the ambulance arrives. This is metering with existing hardware, which cities already do for gating and queue management. Use the same R-style cap and log cross-street waits. It needs a map from each unsignalised junction to its feeder signals, which can be built once with sumolib. *(opinion)* This is the most deployable answer to the unsignalised problem and would be original in a thesis.
4. **Short-range warning, modelled honestly** (under vote: "move aside" broadcast, V2X EVW). The real-world form is in-vehicle and app warnings: C-ITS EVA/DENM (Flemish Mobilidata HLN-EVA, https://mobilidata-documentation.wegenenverkeer.be/docs/doc/UseCases/UC24), HAAS Alert to Waze and some OEMs (https://haasalert.com/safety-cloud), and Dutch Talking Traffic, where ambulances get absolute priority at iVRIs (https://algoritmes.overheid.nl/en/algoritme/pv29/11899310/intelligent-traffic-control-installation-ivri-at-traffic-lights).
   - *(opinion)* Do not use flashing yellow on signal heads. Under Vienna-Convention practice flashing amber means "proceed with caution", which is the opposite message, and it is a legal non-starter.
   - Model it by raising bluelight `reactiondist` only for equipped vehicles (penetration × compliance grid, 2-5 s reaction delay), plus `changeLane` / `slowDown` on approach lanes of held signals.
   - Treat it as a sensitivity chapter, not a headline.
5. **Robustness and multiple vehicles.**
   - Inject 1-3 s communication latency and ±10-20 m GPS error into the ETA.
   - Add a second ambulance on a crossing route, with a conflict rule.
   - Rerun at three demand levels.

   This is what a procurement engineer will ask about, and it costs only runs.

**Other ideas under vote:**
- **`openGap` on major-road cars** is a 2030s connected or automated vehicle scenario: fine as a "future" arm, but label it imposed control.
- **Signal-preferring routing** is worth one arm with a mild penalty. Live routing has already shown that detours eat the gain (+63 s).
- **65 km/h** is a sensitivity case, as above.

## 4. What would make this thesis stand out to practitioners

- **Report the metrics a TMC uses:**
  - worst-case and 95th-percentile cross-street wait per held signal
  - pedestrian wait
  - number and length of holds
  - recovery time (cycles to normal queue)
  - network delay for 30 min after the event

  The network-wide mean of about 700 halting cars hides local harm.
- **The honest headline:** "signals are solved. The remaining 60% of loss is at unsignalised junctions and behind queues, and signal control can only reach it indirectly (gating, queue flush)." Practitioners know this from experience but rarely see it quantified. That decomposition is the thesis's most valuable finding.
- **A deployment mapping:** which features run on today's controllers via standard preemption inputs, which need central TMC control, and which need V2X.
- **Real Skopje signal timings and coordination** for at least one corridor (ask the city TMC). That turns "fixed-time, offset 0" into a credible baseline and allows real recovery to be measured.
