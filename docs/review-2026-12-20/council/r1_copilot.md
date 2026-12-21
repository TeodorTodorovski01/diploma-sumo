I’m reading the round instructions, then the referenced inputs only.

I’ve confirmed the core evidence is saturated at unsignalised junctions; I’m checking the paired CSVs and raw event tables for precise thresholds and test limits.

## Question 1

**Signal-preferring routing is unlikely to be a major improvement.** The signal approach is already solved: LSRT loses only **11 s/run** there, with 1 stop in 169 signal visits. It loses **172 s/run** at unsignalised approaches, including **49 s/run** in yield queues and **20 s/run** in already-taken-over downstream signal spillback.

A signal-preferring route is therefore not a direct substitute for the remaining control problem. It could help by avoiding known minor-priority approaches and repeated-hotspot edges, but the evidence shows a tradeoff:

- Live rerouting cut stopped time **96 → 44 s/run**, but added **1.6 km** and **63 s mean trip time**.
- Static routes differ from arm to arm: LSRT/p500 edge Jaccard is 0.90–1.0, so route changes can dominate “controller” effects.
- 87% of long-stop time has the ambulance in a queue behind another vehicle, so avoiding the junction is more credible than trying to clear it.

Use a **small, measurable penalty**, not “always choose signals.” A plausible first arm applies a queue-aware edge cost:
`cost = travel_time + 30 s × (minor-priority approach) + 20 s × (known jammed/long-stop edge)`
with a 5 s/minor-only sensitivity arm and a 15 s/edge stop penalty. In SUMO, test static `setVia`/`setRoute` and live `setAdaptedTraveltime` or `setEffort`, both from measured edge states. Replan only after an observed low-speed leader rather than continuously.

Minimal test: matched baseline, static penalty, and live penalty arms, **20 seeds minimum**, plus up to 290 seeds for a 10 s effect. Pass only if trip-time gain is ≥10 s, route distance does not increase >500 m, stopped time improves, and cross-street delay is unchanged or better. Report route overlap and teleports separately.

## Question 2

1. **Repair hold promotion and hard release**
- **Mechanism:** Preserve ring identity and apply the 35 s R cap after ring-to-route promotion; hard-release all holds at 60 s. Expose hold start, promotion, and release in logs. Implement with the existing `_join/_leave/gate` state and `setPhase` only; this is primarily an integrity fix.
- **Evidence:** Two ring-origin holds reached 360 s; 11 route holds exceeded 60 s, totalling ~1540 signal-seconds. LSRT averages 885 signal-seconds held/run.
- **At stake:** Up to 50–75 s/run of held-signal delay for the ambulance; realistic ambulance gain unknown or zero.
- **Car risk:** Low–medium; holding >35 s associates with 13.7 extra halting cars.
- **Credibility:** High for correctness, low for promised ambulance benefit.
- **Test:** LSRT vs LSRT with hold audit/fix, 20 matched seeds. Pass: zero unexplained holds >35 s and no hold >60 s; no ambulance-time or halting-car worsening.

2. **Queue flush on route signals**
- **Mechanism:** At takeover, select the existing route-green phase with `setPhase` and extend it using `setPhaseDuration(phase_duration)`, setting lead from startup loss plus queue length × discharge headway. Respect downstream occupancy and normal yellow/all-red.
- **Evidence:** 20 s/run loss in signal spillback; all six LSRT spillback events had the signal already taken over.
- **At stake:** Upper 20 s/run; realistic 5–10 s if downstream space exists.
- **Car risk:** Medium; over-discharge can move the downstream queue. Guardrail cross-street delay ≤5 s/run.
- **Credibility:** Medium–high.
- **Test:** LSRT, fixed green, downstream-aware green; 20 matched seeds. Pass: ≥10 s lower stopped time and ≥10 s lower approach loss, no cross-street-delay or teleports increase.

3. **Create a bounded yield-junction gap**
- **Mechanism:** When the ambulance is at the minor approach queue, identify major-road foes with `getLeader`/lane vehicle lists, then apply TraCI `slowDown` or `openGap` for 10–20 s. Restore normal speed after the ambulance clears; never force the junction.
- **Evidence:** Yield queues cause 49 s/run stopped time; 622 s occurred at one hotspot junction. 87% of long-stop seconds are behind another vehicle.
- **At stake:** Upper 49 s/run; realistic 15–25 s.
- **Car risk:** Medium; 2–5 s major-road delay and possible braking/conflicts.
- **Credibility:** Medium, because benefits rely on cooperative major-road vehicles.
- **Test:** LSRT vs gap arms of 10/20 s, 20 seeds. Pass: ≥15 s lower yield-junction delay, <5 s major-road delay, and no conflict or collision increase.

4. **Leader-aware live rerouting**
- **Mechanism:** Log `getLeader`; only call `setRoute`/`setAdaptedTraveltime` when the route edge has a leader below 2 m/s or known recent stops, with a route-cost penalty on minor links and hot edges. This is the new idea: routing is reactive to an identified queue, not generic live rerouting.
- **Evidence:** Live rerouting cut stopped time 96 → 44 s, but route lengths rose 1.6 km and trip time by 63 s. Minor-road and hotspot losses are concentrated.
- **At stake:** Upper 55 s of stopped-time recovery; realistic 15–30 s net after detours.
- **Car risk:** Low from ambulance controls, but longer routes may expose other traffic to it.
- **Credibility:** Medium–high.
- **Test:** Static LSRT, continuous rerouting, and leader-triggered rerouting arms, 20 seeds. Pass: ≥10 s trip-time gain, stopped time lower, mean route length increase ≤500 m.

5. **Ring inflow interlock**
- **Mechanism:** Before releasing a ring green toward the ambulance route, check route-edge downstream occupancy using lane counts. Hold the ring red or release no later than 20 s if it would feed additional vehicles onto that edge. Log ring outflow and route-edge occupancy.
- **Evidence:** Mid-edge loss exceeds p500 by 5.8 s/run; ring holds consume 514 signal-seconds/run. The ring-green feeding hypothesis is untested.
- **At stake:** Up to 6 s/run, possibly more in the four edge-heavy seeds.
- **Car risk:** Low–medium; may simply shift congestion away from route edges.
- **Credibility:** Medium.
- **Test:** LSRT vs ring interlock vs 20 s ring cap, 20 seeds. Pass: ≥5 s less mid-edge loss and no cross-street-delay increase >5 s/run.

6. **Sweep the T takeover floor**
- **Mechanism:** Set the trigger floor to 12, 16, and 20 s while preserving ETA and queue estimates; keep Q. Record join, pass, ring, route, and hold duration.
- **Evidence:** T is active in 91% of LSRT triggers, adds roughly 116 signal-seconds/run, yet slow approaches fall 20.9% → 7.3% from LSR to LSRT. Line stops are unchanged: 1/153 vs 1/168.
- **At stake:** Upper 10 s ambulance time, 100 signal-seconds/run in traffic-light red.
- **Car risk:** Medium from longer route/ring holds.
- **Credibility:** Medium.
- **Test:** 12/16/20 s floors, 20 matched seeds. Pass: ≥10 s lower trip time and no >5 s cross-traffic delay; otherwise keep 20 s for stopping robustness only.

**Methodology:** Primary outcome is ambulance trip time, with stopped time, route distance, 95% paired CI, teleports, halting cars, and cross-street delay. Treat 339 teleport-resolved stopped seconds as artefacts, not controller gains.

