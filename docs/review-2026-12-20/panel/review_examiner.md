# Examiner review: ambulance signal priority in Skopje, generation 3 ("bubble3")

Reviewer role: traffic engineering / traffic-flow examiner. Sources: panel CONTEXT.md, council BRIEF, SYNTHESIS, the three findings files, BUBBLE3-SPEC, `analysis/final/*.csv`, the report, and `newskopje/build.sh`. Points marked **[checked]** I verified myself with read-only scripts. Literature marked *(from memory)* has not been re-verified online by me.

## 1. Methodology audit

**Verdict.** The engineering is careful, and the loss decomposition is better than most master's theses. The test bed, however, is not validated. As it stands the thesis can claim results "in a plausible synthetic Skopje", not "in Skopje".

**Fix, or disclose and test, before the defence:**

1. **The baseline signal timings are fictional.** All 123 signals are netconvert-default `type="static"` programs **[checked]**, not Skopje's timings, while the city's TMCC runs about 90 intersections adaptively (repo notes). Signal *locations* come from OSM tagging filtered by `--tls.discard-simple`, `--tls.join` and `--tls.uncontrolled-within`. So which junctions count as "unsignalised" depends on how complete the OSM tagging is. That matters because it underpins the main finding (91% of stopped time at priority junctions). Check the top-20 stop junctions against imagery or Street View.
2. **Demand ×1.9 is a stability choice, not a calibration.** HANDOFF picked 1.9 because in the pilot "the ambulance arrives, ~2% teleports". `docs/report/BRIEF.md` calls 2.2 the AM peak, and the report says 1.9 is "about 95% of the real peak". There is no count or travel-time validation (no GEH statistic). Run a sensitivity at 1.5 / 1.9 / 2.2 for regular, p500 and LSRT. How the gain scales with load is itself a result.
3. **There is no steady state at departure.** On seed 23 the running vehicles are 2953 at 600 s, 3900 at 900 s (departure), 4462 at 1200 s and 5380 at 2400 s **[checked]**. The network is still loading for the whole trip. Plot accumulation per seed, and either delay the departure or call the scenario a loading peak.
4. **The power statement is wrong.** The paired SD of LSRT − p500 is 86.6 s **[checked]**. The "~290 seeds for 10 s" figure is (1.96·87/10)², which buys a ±10 s CI half-width at roughly 50% power. 80% power at α = 0.05 needs about 590 seeds, and about 1200 at the Holm-level α of 0.05/32. Conclude "differences under ~40 s are unresolvable at this n" and report equivalence bounds (TOST).
5. **The common random numbers work. Say so.** The per-seed trip-time correlation between LSRT and p500 is 0.97, while the between-seed SD is about 350 s because each seed draws a random OD of at least 8 km **[checked]**. The pre-treatment state is identical across both batches: at t = 899 s seed 23 has running 3900 and halting 1002 in ns20 regular, p500 and legacy and in b3 LSRT **[checked]**. The residual 87 s is genuine post-treatment chaos. **But** with an identical state and a route fixed at departure, the driven edges should be identical, yet 0/20 routes match (Jaccard 0.90–1.0). Find out why: a controller `setRoute`, rescue-lane effects, or internal edges in the Jaccard. If the routes are not fixed, the "static" arms are partly live arms.
6. **Teleport artefacts.** `time-to-teleport` is unset, so the default of 300 s applies. The two largest stops (339 s, 18% of LSRT stopped time) end with jam teleports, and the baseline has about 26 teleports per window. Re-run the tail seeds with `--time-to-teleport -1` and report the metrics with and without teleport-resolved events.
7. **The car-cost metric is too blunt.** Paired by seed (n = 19), vs regular **[checked]**:

   | Metric | LSRT − regular | p500 − regular |
   |---|---|---|
   | Arrivals in window | −19.6, 95% CI [−33, −7] (−0.3%) | −1.9, CI [−14.5, +10] |
   | Mean speed (m/s) | −0.018, CI [−0.035, −0.001] | +0.005, CI [−0.006, +0.017] |

   Mean halting (+6.4, CI [−0.5, +13.5]) misses both. Add these measures: total vehicle-hours of delay (including vehicles still en route at window end), cross-street delay at held signals, recovery time, and an MFD trace per arm. The cost is small, but it is not zero, and p500 does not pay it.
8. **Set A was the design set.** L, S, R and T were tuned on it. Run set B (seeds 34–69) frozen, with a pre-registered primary family (LSRT vs regular, on trip time and vehicle-hours delay). Everything else is exploratory. Holm + Wilcoxon + bootstrap is sound. Keep it.

## 2. Why ~91% of the residual loss is at unsignalised priority junctions

Theory predicts this. It is the thesis's most valuable finding.

- **Gap acceptance caps the minor stream.** Harders-type capacity is c = q_p·e^(−q_p t_c) / (1 − e^(−q_p t_f)), the family behind the HCM two-way-stop method *(from memory)*. With t_c ≈ 6 s and t_f ≈ 3.5 s, a major flow of 900 veh/h leaves about 340 veh/h for the minor approach, and 1200 veh/h leaves about 240 veh/h. At ×1.9 many minor approaches are oversaturated, and the ambulance is *in the queue* in 87% of long-stop seconds. Giving the ambulance more privilege (`jmIgnore*`) cannot fix the cars ahead of it.
- **SUMO amplifies this.** With `impatience = 0`, drivers never force-merge, which is a known deadlock source and matches the teleport-resolved stops. There is also no opposite-lane modelling, while a real ambulance on a one-lane road overtakes on the left. Part of the 91% is therefore a model artefact. Say so.
- **Spillback and queue flush.** The queue ahead clears at t ≈ l_s + n·h_s (≈2 s startup + ≈2 s per vehicle per lane). The LWR start wave runs back at about 4–6 m/s, so a 100 m queue costs about 20 s before the ambulance even moves. In all 6 spillback events the signal was *already* taken over. That points to **no downstream receiving capacity**, not late green, and a flush into a blocked exit does nothing.
- **Gating and perimeter control** is the MFD-consistent remedy: meter inflow at the boundary of a protected region (Geroliminis & Daganzo 2008, TR-B 42(9); Keyvan-Ekbatani et al. 2012, TR-B 46(10) *(from memory)*). For an EV it becomes a *moving* protected region over the next 300–600 m. Count the queues it stores upstream as car cost.
- **Gap creation.** A forced gap G passes about (G − t_c)/t_f + 1 minor vehicles. An ambulance 10 vehicles back therefore needs about 40 s of major-stream stop. That is a temporary signal, so model it as one (idea 2 below), not as ad-hoc `slowDown` calls.
- **Signal-preferring routing** is justified because signalised junctions are controllable and priority junctions are not. Live routing (stops 96 → 44 s, trip +63 s) shows that the cost function, not the idea, is wrong.

## 3. Top 5 for generation 4 and the research design (ranked)

1. **Controllability-aware routing.** The route cost adds the expected minor-approach delay for each `m` link, from gap-acceptance capacity using the live major flow, and stays at zero on signalised links. *Test:* sweep penalty weights {0, 0.5, 1, 2}, freeze them before set B, and judge trip time by TOST plus paired Wilcoxon vs LSRT.
2. **Emergency-only signals at critical priority junctions.** Build the junctions with an `off` TLS program (normal priority rules apply) and switch to an EV program on approach. MUTCD Chapter 4G emergency-vehicle signals are a real precedent *(from memory)*. This is the honest form of the user's "take over an uncontrolled junction" idea. *Test:* pick junctions by a structural rule (major flow > X), not from set-A stops, and sweep k = 0/5/10/20, reporting ambulance gain per junction and cross-street delay.
3. **Storage-aware queue flush plus feeder gating.** The lead time is l_s + n_q·h_s + L_q/w. If downstream occupancy is above a threshold, hold the signals feeding the exit link red. *Test:* a diagnostic re-run of s23/s30 with per-second phase and queue logs, then set B, using spillback stopped time as the mechanism metric.
4. **Connected-vehicle EV warning as a sensitivity surface.** This covers the user's "move aside" broadcast and the ETSI/C-ITS EVW and SAE J2735 EVA messages: equipped vehicles get `changeLane`/`slowDown`. *Test:* a penetration × compliance grid (0/25/50/100%) with 2–5 s reaction times and SSM-device conflict checks, reported as a response surface, not as a headline.
5. **Research design: oracle bounds and n.** Add an oracle arm (ambulance on an empty route) as the ceiling and keep p500 as the state of practice, then report the share of the achievable gain each controller captures. Raise n with several demand seeds per OD in a mixed model (OD as a random effect). Keep the ambulance speed (65 km/h or not) identical across arms, because it is a scenario parameter, not a controller gain.

## 4. Publishability

The work is publishable after the fixes, framed correctly. The message is not "bubble3 beats p500" (it does not). It is: **once signal priority is solved (90% of signal delay removed, equivalent to simple 500 m preemption), the residual EV delay moves to unsignalised junctions and queues that signal priority cannot reach.** Few papers show this.

- **SUMO User Conference (EPiC series):** achievable now, with items 1–7 disclosed and set B run.
- **IEEE ITSC or the TRB Annual Meeting:** needs a validated base (signal types, demand sensitivity), the corrected statistics, the better car-cost metrics, and one generation-4 mechanism (idea 1 or 2) tested out of sample.
- **Transportation Research Part C:** additionally needs a second network, several demand levels, a published baseline (for example Bieker-Walz & Behrisch 2019, doi:10.29007/sj1m, or max-pressure / EMVLight), and an analytical gap-acceptance plus storage model that predicts where residual delay will appear.
