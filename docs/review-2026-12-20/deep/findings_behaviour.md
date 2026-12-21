# What bubble3 actually does, and where it wastes time or cars

Read-only analysis of signals.csv, amb_fcd.xml, summary.xml and the code. No SUMO run, no code edited.
Scripts: extract.py, build.py, sumry.py, a1..a11.py, charts.py (this folder). Charts: chart1_timing.png, chart2_stops.png, chart3_letters_cars.png.
Seeds: 20 (1 2 3 4 6 9 13 15 16 18 19 20 22 23 24 25 26 29 30 33). Seed 15 crashed in regular, bubble2 and LSR (static), so every static paired number uses n=19; live numbers use n=20.
Ambulance times come from my own parse of amb_fcd.xml (they match per_run.csv: stops and stop seconds agree for seeds 3 and 6).

## 0. Short version

1. The takeover timing is not the problem. Of 1236 signal takeovers over 8 arms, 7 had any stop at the stop line (229 s, 208 s of it one bubble2 jam). In LSRT it is 1 of 168. "Too late" does not happen.
2. The takeover is early, not late. LSRT takes a signal over a median 27 s before the ambulance passes (ETA says 20 s). LSR (no T) takes it 17 s before and has the same number of full line stops (1 of 153). But T does buy smoother approaches: share of route signals where the ambulance drops under 5 m/s in the last 30 s is 20.9% in LSR vs 7.3% in LSRT (slow seconds 3.9% vs 2.2%). So T's extra ~10 s of red per route signal is not wasted; its size (20 s) is untested.
3. L (cap) never fires. In 20 LSRT runs there is exactly one escalation step in total (level 1). S (stuck gate) is what killed escalation. bubble2 had 230 escalation steps, TEQ (no L, S) had 187.
4. R (35 s ring cap) fires a lot: 114 of 344 ring holds (33%) end at exactly the cap. Without R, ring holds go to 120+ s (26 of them in LSTEQ). Holds beyond 35 s are associated with about 13.7 extra halting cars per signal held (CI 10.1 to 16.3; confounded by existing jams). Normal holds (35 s or less) show no measurable car cost.
5. E and Q are almost never decisive. T's 20 s floor decides 91% of takeovers, so Q (which only adds 2 s per queued car) only matters when 5 or more cars are halted on the route. E only fires when the ambulance is under 5 m/s in the last 30 s before a signal: that is 7 to 9% of signals.
6. The p500 vs LSRT "stop time" gap (median 7 vs 14.5 s) is a heavy-tail median artifact. Total stopped seconds are equal (mean 89.8 s p500, 89.3 s LSRT, n=19). LSRT stops less at signals and in junction boxes, but loses it back on unsignalised edges in 5 or 6 seeds with LSRT-only stops of 30 to 170 s.

## 1. Event inventory (signals.csv)

| event (controller) | meaning in code | count in 20 LSRT runs | per run |
|---|---|---|---|
| trigger (bubble), seconds = ETA | Bubble2.step: a route signal reaches `eta <= need(cars)` and joins; seconds is the ETA at that step | 196 | 9.8 |
| join (bubble), seconds = ring | `_join`: signal taken over. ring 0 = route signal, 1+ = ring signal | 538 | 26.9 (9.7 route, 17.2 ring) |
| leave (bubble), seconds = hold | `_leave`: signal released (yellow, then program) | 538 | same |
| escalate (bubble), seconds = level | `escalate`: level changed; 0 = reset | 2 (one step to level 1 plus its reset) | 0.1 |
| switch / extend (fixed, p500) | `preempt`: switch = a red turned to green phase; extend = green phase lengthened, logged every step | p500: 104 switch, 5764 extend | 5.2 and 288 |

Every join of a route signal has a trigger, except joins forced by escalation. Rings follow their route signal. No event is logged for the S gate, the L cap, the R drop, the T floor, E or Q, so I inferred them (sections 3 and 4). Hold-end events for R are plain `leave` events with hold about 35 s.

## 2. Takeover timing (measured)

Lead = ambulance pass time at the signal (leaving its approach edge, from amb_fcd) minus join time.

| arm | route signals taken over | lead q10 / median / q90 (s) | held after passing: median / q90 (s) | ETA at takeover, median (s) |
|---|---|---|---|---|
| LSRT static | 168 | 22 / 27 / 44 | 2 / 12 | 19.7 |
| LSR (no T) static | 153 | 10 / 17 / 38 | 2 / 10 | 9.9 |
| LSRTEQ static | 160 | 21 / 27 / 51 | 2 / 12 | 19.7 |
| LSRT live | 137 | 21 / 26 / 34 | 2 / 12 | 19.5 |
| bubble2 static | 154 | 10 / 17 / 342 | 2 / 24 | 10.0 |
| p500 static (first request to pass) | 157 | 16 / 34 / 51 | n/a (no hold: phase runs out) | n/a |

- Too late: lead is never below 9.35 s (1st percentile, 1236 takeovers, all arms). Stops at the line during a takeover: LSRT 1/168 (9 s), LSR 1/153 (1 s), LSTEQ 1/166 (1 s), TEQ 1/161 (1 s), LSRT live 1/137 (2 s), bubble2 2/154 (one is the 208 s jam). p500 stops at the line 0.25 times per run (1.7 s/run) vs LSRT 0.10 (0.4 s/run).
- Prediction error: the actual lead exceeds the free-flow ETA by a median 6.4 s (q10 1.7, q90 22.9). Only 1.4% of takeovers are later than ETA. So the ETA is a safe lower bound, about 6 s optimistic, and the floor adds more on top.
- Too early: hold after passing is short (median 2 s, p90 12 s), so release is fine. The cost of "early" is the lead: LSRT holds route signals for a median 35 s (p90 43 s) and ring signals 28 s (p90 35 s) = about 885 signal-seconds of takeover per run (514 ring, 372 route).
- Long holds are rare but heavy. LSRT route holds of 60 s or more: 11 of 168, 6 of them 120 s or more (seeds 6, 19, 23, 30). They happen when the ambulance itself is standing in a queue (the takeover has no MAX_PRESENCE like p500 has). Ring holds above 40 s still exist in R arms: 2 in LSRT, max 362 s (seed 23), 4 in LSRTEQ (max 422 s). Measured: both ring holds above 360 s in LSRT (seed 23, 360 s and 362 s) are signals that are on the ambulance's own route pass list, so they were promoted from ring to route while held. `gate()` in bubble3.py only drops entries whose current plan ring is not 0, so a promoted signal escapes the 35 s cap. (The code reading is mine; I did not run it.)

## 3. Does each letter fire? (measured unless marked)

| letter | evidence | verdict |
|---|---|---|
| L (cap level 2) | LSRT 1 escalation step in 20 runs; cap needs level 2. LSRTEQ 0, LSR 0, LSTEQ 0. | Dead in this data: S already prevents reaching level 2. Cannot say which of L or S is responsible (no arm has L without S). |
| S (stuck gate) | TEQ (no L, S) 187 escalation steps, bubble2 230; LSTEQ (L, S, no R) 0. | Fires constantly and blocks nearly all escalation. Good for cars (section 4). Side effect: when the ambulance is stuck at a priority junction (dist to next signal > 25 m, or a leader within 15 m) nothing at all acts. See the long stops in section 5. |
| R (ring max 35 s) | LSRT: 114 of 344 ring holds are 34.5 to 40 s (33%). LSR 85 of 383 (22%). LSTEQ (no R): ring p90 72.8 s, 26 holds of 120 s or more. LSRTEQ vs LSTEQ ambulance time n=19: median 0, mean 30.8 s faster with R (9 faster, 5 slower, 5 ties). | Fires on a third of ring holds. Useful: it removes the long ring holds that cost cars. But a third at the cap also means rings are held longer than the ambulance needs them. |
| T (lead floor 20 s) | LSRT: 91% of triggers have ETA in (19, 20.5]; LSR: median ETA 9.9 s. LSRT vs LSR ambulance time n=19: median 4 s faster, mean 25.7 s faster (11 faster, 6 slower, 2 ties), driven by seed-level chaos. Line stops: 1/168 vs 1/153. Total hold: 885 vs 769 signal-s/run (+15%). | Fires on nearly every signal. No gain in full stops at the line, but it cuts slow approaches (any second under 5 m/s in the 25 s before the last 5 s: 20.9% of signals in LSR, 7.3% in LSRT, 12.4% p500, 13.5% bubble2). Costs +10 s of red per route signal and its rings. Total-time benefit is not separable from noise (paired LSRT-LSR n=19 above; official regular-vs-arm: LSRT -95.7 s mean, LSR -70.0 s, no direct LSRT-vs-LSR test in paired_stats.csv). |
| E (slow ETA) | Share of seconds with ambulance under 5 m/s in the 25 s before the last 5 s before a signal: 1.7 to 2.2% (static), 1.2 to 1.7% (live). Signals with any such second: 7.1 to 9.0%. E can only raise the ETA, so it can only make a takeover later. | Rarely fires; can only hurt when it does. I cannot separate E's effect from Q's in the data. |
| Q (all lanes) | LSRTEQ vs LSRT: triggers with ETA above 20.5 (the floor no longer decides) rise from 9.2% to 22.6% (static), 3.8% to 4.9% (live). First divergence in 12 of 19 static seeds: LSRTEQ joins 1 to 43 s earlier (eta 21 to 57 s, so 5 to 23 queued cars). | Works as designed when 5 or more cars are halted on the route. Below that the T floor (need = max(10+2c, 20) so c < 5 is hidden) covers it. |

### Why E and Q had no effect under live routes (LSRTEQ identical to LSRT in 15 of 19/20 seeds)

Measured:
- Identical result means identical trigger times (the sim is deterministic). In live LSRT vs LSRTEQ, trigger times differ in only 37 of 172 matched triggers, all in 5 seeds (6, 29, 30, 33, plus seed 1 by 30 s at the very end). In the other 15 seeds every trigger time is equal.
- Under live routing the ambulance meets fewer queues: 2.7 stops per run (static LSRT 4.25), and only 3.8% of triggers have ETA above 20.5 (static 9.2%). Q needs at least 5 halted cars on the route within the 20 s window to change anything because of the T floor.
- The ambulance is almost never slow near a signal (E needs under 5 m/s): 1.2% of seconds.

Hypothesis (not tested): live rerouting steers the ambulance around queues, so there is nothing for Q and E to see.

Slower in 4 live seeds: LSRTEQ minus LSRT = +56 s (seed 6), +312 s (29), +111 s (33), +6 s (30); faster by 71 s in seed 23 (its matched triggers are equal, so the divergence came from a route or unmatched signal I did not trace). In those seeds Q moved the first trigger 2 to 5 s earlier, then the runs diverged chaotically (the whole later route changes). One earlier takeover is not a cause of 312 s; it is a butterfly effect. n=5 seeds cannot show that Q hurts.

### Why LSRTEQ differs from LSRT in static runs

Measured: in 12 of 19 seeds the first trigger differs, always by Q (earlier join, 1 to 43 s) except one 1 s later (seed 19). Any difference shifts a signal state by a step and the traffic after that diverges. Duration differences LSRTEQ minus LSRT (n=19): -299 s (seed 33), -45 (29), -40 (19), -20 (24, 30), +12 (23), +11 (6), others 5 s or less, 7 ties. Mean -21.8 s, median 0, 9 faster, 3 slower. One seed (33, -299 s) carries the mean: without it the mean is about -6 s. Treat as noise plus a possible small Q gain; not proven.

## 4. Car cost (measured, with limits)

Method: summary.xml halting minus the matching regular run (same seed), in 30 s bins from ambulance start to arrival + 300 s, regressed on the number of signals held 30 s earlier (run fixed effects, bootstrap over seeds). Global halting is about 700 cars, so only large effects are visible.

- Signals held longer than 35 s: associated with +13.7 halting cars per signal held at one time (CI 10.1 to 16.3), 114 runs from 6 arms. This is an association, not a proven cost: long holds also happen because the ambulance is already stuck in a jam, and the lag and the subtraction of the regular run do not remove that reverse path. Most of the effect comes from TEQ and bubble2 escalation runs. Per-arm: bubble2 13.3, TEQ 13.0, LSTEQ 19.7.
- Normal holds: ring held (35 s or less) -1.3 cars (CI -5.7 to 1.6); route held -10.2 (CI -31.9 to 14.6). Not different from zero. The data cannot show a cost for normal 20 to 35 s holds.
- Mean extra halting (arm minus regular): LSRT +8.5 cars, LSRTEQ +5.6, LSR +10.0, LSTEQ +15.5, TEQ +157.9, bubble2 +177.6; live LSRT -2.5. None of the bubble3 values is distinguishable from 0 (seed median 1.4 to 7).
- Signal-seconds held beyond 35 s per run: bubble2 12173, TEQ 9640, LSTEQ 542, LSR 121, LSRTEQ 131, LSRT 104 (71 route, 33 ring), LSRT live 27. At 13.7 cars per held signal, LSRT's 104 signal-s per run averages out to about 1 car at a time. The car problem of bubble and bubble2 is solved by R+S+L (the ring-hold runaway); what remains is small.

Which decisions cost the most cars (ranked, measured): (1) ring junctions held beyond 35 s (LSTEQ, TEQ, bubble2: thousands of signal-s per run); (2) escalation, which creates (1); (3) route holds of 60 s or more while the ambulance waits in a queue (LSRT 11 route holds, about 1540 signal-s, plus 2 ring holds of 722 signal-s, over 20 runs; seeds 6, 19, 23, 26, 30). I could not link single holds to car spikes: the 1 s global halting count is too coarse and edgedata has 300 s intervals.

## 5. Why p500 shows less stopped time than LSRT (measured)

Per-run median stop seconds: p500 7.0, LSRT 14.5 (per_run.csv, 20 seeds); my fcd recount (19 seeds) 12 vs 21. But:
- Mean per seed: p500 89.8 s, LSRT 89.3 s (my stop definition). Official amb_stoptime in per_run.csv, same 19 seeds: mean 83.9 s for both p500 and LSRT, median 7.0 vs 13.0. Median paired difference 0, LSRT worse in 6 seeds, better in 8.
- By place (seconds per run, 19 seeds): at the signal line p500 1.7, LSRT 0.4; junction box p500 18.2, LSRT 7.8; unsignalised edge p500 67.0, LSRT 77.6. LSRT stops fewer times (4.25 vs 4.8) but its mean stop is longer (20.2 vs 18.1 s).
- LSRT-only long stops (30 s or more on the same edge, not in regular or p500 in that seed): seed 33 (edge 229976343, 168 s, ring-1 junction 44 m away just handed back), seed 19 (-175168758#1, 64 s, ring-1 junction 92 m away; bubble2 232 s there), seed 29 (-229580790#0, 51+39 s; LSR 94+71 s; no held signal within 700 m), seed 13 (223263741#1, 31 s). Seed 23 (edge 445835813): LSRT 194 s, p500 237 s, regular 0.
- 13 of the 19 LSRT stops of 25 s or more are shared with regular and p500 (the same jam edges 465617657, 30003408#1, 35784334, 177629068#0). Signals cannot fix them.
- p500 wins seeds 19 (+57 s LSRT), 29 (+86), 33 (+133), 13 (+25), 6 (+31); LSRT wins seed 25 (-307 s) and several small ones. The seed 25 win for LSRT (21 s vs 328 s) is a p500 junction-box stop of about 300 s.

Hypothesis (not proven): the LSRT-only stops at priority junctions near a just-released ring junction come from queues that the ring hold built and released. For seed 33 I saw the release at t=1950 and the stop at 1981, but I did not trace the vehicle queue.

## 6. Ranked improvement ideas (evidence, size at stake)

Seconds are ambulance time, cars are halting cars. Estimates are the upper bound the data allows, not forecasts.

1. Cap route holds like p500 does (MAX_PRESENCE), and make R cover signals promoted from ring to route (remember the join ring, apply the 35 s cap to it). Evidence: two 360 s ring-origin holds in seed 23 (measured, see section 2). Route holds of 60 s or more: 11 in LSRT, about 1540 signal-s over 20 runs, while the ambulance waits in a queue; the ring signals joined to them stay red too (ring holds up to 362 s). A 60 s hard release would remove roughly 1000 to 1500 signal-s over 20 runs (50 to 75 per run) and about 1 car at a time at 13.7 cars per signal, in the 6 seeds that have them. No evidence the ambulance gains from a held green when it is in a queue.
2. (Hypothesis, no car benefit shown) Shorten ring holds. Ring junctions take 514 of 885 signal-s per run; a third hit the 35 s cap; the lead beyond need is large (ring hold median 28 s). Join ring junctions only when the parent is within about 10 s, or shorten the cap to 20 s. The regression found no car cost for ring holds of 35 s or less (-1.3 cars, CI -5.7 to 1.6), so this is about wasted red time, not shown car cost. At stake: about 250 signal-s of red per run (half the ring time); ambulance effect unknown, because no arm tests rings off. Needs one run set with depth 0 or ring cap 20 s.
3. Keep T, but test a smaller floor (about 14 s) before changing it. Evidence for keeping: slow approaches fall from 20.9% (LSR) to 7.3% (LSRT) of signals. Evidence it may be oversized: full line stops are 1/153 without T and 1/168 with T; the actual lead beats the free-flow ETA by 6.4 s median (q10 1.7 s), and lead q1 is 9.35 s. T adds 10 s of red per route signal (+116 signal-s per run, +15% hold). At stake: up to about 100 signal-s per run; ambulance time effect within noise (paired median -4 s, mean -25.7 s, n=19, 11 faster, 6 slower). A floor sweep (12, 16, 20) is the cheapest experiment.
4. Fix the stuck case S leaves alone. When the ambulance stops at a priority junction, S blocks escalation and nothing acts. LSRT-only stops of 30 to 170 s at priority junctions in seeds 13, 19, 29, 33 (about 450 s over 4 seeds). Worth it only if a cheap action exists, for example release held ring signals within 100 m of the ambulance's stopped edge (the data show ring-1 junctions 44 to 92 m away in 2 of 4 cases). Hypothesis; needs a targeted test.
5. Use E only as a reducer of Q's effect, or remove it. E fires in 7 to 9% of signals and only delays; no evidence it helps. At stake: simplicity; roughly 0 s.
6. Keep Q. It fires when 5 or more cars are halted and then gives 1 to 43 s earlier takeover. Static gain 21.8 s mean is one seed (33, -299 s); live shows a loss of the same size in seed 29 (+312 s). Q is correct in principle; the evidence is too noisy to claim a gain.
7. Report the stop-time metric differently. Median of per-run stopped seconds is dominated by 4 to 6 seeds; the mean or the stop-at-signal count tells the real story (LSRT line stops 0.1 per run vs p500 0.25, regular 2.4).

Not worth doing: faster takeover (nothing is late), L (never fires), more escalation (it was the car disaster in bubble and bubble2).

## 7. Limits

- n=19 or 20 seeds; seed-level chaos moves ambulance time by hundreds of seconds, so any single-seed effect is weak. Paired medians are mostly 0.
- Hold lead uses first fcd sample after the approach edge (about 1 s late), and the event time of the step in which join was logged.
- Car cost uses global halting at 1 s and a lagged regression; it cannot see local cost at a single ring junction. edgedata is 300 s intervals.
- No ablation exists for L alone, S alone, rings, or E alone. Attribution to a single letter is by arm differences only where stated.
- p500 "lead" is first logged request (within 500 m), not a takeover time; the 288 extend events per run are repeated logs, not holds.
