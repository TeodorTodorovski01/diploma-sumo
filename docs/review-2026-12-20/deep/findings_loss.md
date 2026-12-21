# Where bubble3_LSRT loses ambulance time (and where it loses to p500)

Data: 20 seeds (1 2 3 4 6 9 13 15 16 18 19 20 22 23 24 25 26 29 30 33), ambulance `amb0` per-second trace (amb_fcd.xml) + signals.csv.
Static arms: regular, p500, bubble3_LSRT (+bubble2, PD). Live arms: regular_live, p500_live, bubble3_LSRT_live. Network: b3/code/newskopje/newskopje.net.xml.
Scripts and CSVs are in this folder (extract.py, an.py, stops.py, paired.py, sig.py, why.py, mid.py, excess.py, charts.py).
Charts: chart1_where_time_is_lost.png, chart2_LSRT_vs_p500.png, chart3_stops_and_signals.png.

## How "loss" is measured (read this first)
- loss(s) = sum over trace seconds of (1 - v / (1.15 * speed limit)), capped at 0 above the limit. Same definition as analysis/ns20/why_bubble2.
- Categories (a trace second is in exactly one): **signal approach** = last 150 m of an edge that ends at a traffic_light node, plus inside the junction; **unsignalised approach** = last 50 m of an edge ending at a non-signal junction, plus inside it; **last edge** = "other"; everything else = **mid-edge**.
- Caveat 1: a big part of "loss" is irreducible: LSRT 282 s/run loss, of which only 81 s is full stop and 26 s crawl (<5 m/s); 175 s is driving at 5 m/s or more but below 1.15x the limit (traffic, curves, junction turns). So I also give an **excess** measure: trip time on each edge minus that edge's 10th-percentile time over all arms and seeds (edges with >=8 visits, covers 74% of trip time). It is a softer "what a clean run would do" reference, not a true free-flow baseline.
- Caveat 2: the data has no signal colour, so "green on arrival" is judged by the ambulance's own behaviour (stopped / slowed in the last 150 m), not by the phase.
- Caveat 3: routes are not identical between arms even for static routes (Jaccard of edge sets, LSRT vs p500: mean 0.95, min 0.90; 0/20 identical), so per-seed pairing is not a clean controlled comparison. Once a run diverges, traffic diverges.

## MEASURED FACTS

### 1. Decomposition (mean per run, n=20 seeds per arm; sums over 20 seeds in brackets)
| arm | trip s | loss s | stopped s | loss at signal appr. | loss at unsignalised appr. | loss mid-edge | stopped at signal / unsig / mid |
|---|---|---|---|---|---|---|---|
| regular | 1273 | 369 | 144 | 115 (31%) | 165 (45%) | 88 (24%) | 78 / 61 / 5 |
| p500 | 1209 | 283 | 81 | 14 (5%) | 175 (62%) | 91 (32%) | 2 / 73 / 6 |
| **bubble3_LSRT** | 1208 | 282 | 81 | **11 (4%)** | **172 (61%)** | **97 (34%)** | **0.3 / 73 / 7** |
| LSRT_live | 1271 | 223 | 26 | 7 | 130 | 84 | 0 / 25 / 0.2 |
| p500_live | 1245 | 236 | 46 | 8 | 148 | 78 | 0.2 / 46 / 0.2 |
| regular_live | 1406 | 340 | 93 | 77 | 171 | 90 | 43 / 50 / 0.2 |
LSRT totals over 20 seeds: loss 5632 s = signal 219 (4%), unsignalised 3440 (61%), mid-edge 1937 (34%), last edge 36 (1%). Stopped 1613 s, of which 1468 s (91%) is at unsignalised junction approaches, 139 s mid-edge, 6 s at signals.
Excess measure (LSRT): 103 s/run = mid-edge 43, unsignalised approach 56, signal approach 4.
Signals are already essentially solved: vs regular, LSRT removes 104 of 115 s/run of signal-approach loss (90%) and 78 of 78 s/run stopped time at signals.

### 2. LSRT vs p500, paired per seed (n=20)
- Trip time LSRT - p500: mean -1.1 s, median -5 s, LSRT slower in 8/20 seeds, bootstrap 95% CI of the mean [-39, +32] s, sd 87 s. **No detectable difference.** (Same CI for context: LSRT vs regular mean -96 s, CI [-129,-65], 19 seeds.)
- By category (mean per run, LSRT minus p500, negative = LSRT better): signal approach **-3.4 s**, unsignalised approach -3.1 s, mid-edge **+5.8 s**, last edge -0.5 s. Stopped time -0.3 s.
- Seeds that drive it: 33 (+130 s), 19 (+128), 29 (+122), 13 (+33), 2 (+31) against 25 (-292), 4 (-64), 26 (-34), 30 (-22). Seed 25 alone (-292) cancels the three big losses; without seeds 19, 29, 33 the mean is -24 s, without 25, 19, 29, 33 it is -7 s.
- Top junctions by summed loss difference (LSRT - p500), all unsignalised, almost all in one seed each: 170703030 (+185 s, seed 33, one 167 s stop), cluster_293900281_3815654738 (+106 s, 5 seeds), 6275293489 (+64, seed 19), cluster_1839677224_506936801 (+49), 4520378501 (+39), 1839001073 (+32), 2887575422 (+26), 12188773818 (+22), 3818709844 (+16), 2000505735 (+16), cluster_12540075726_2458479663 (+14, **the only signalised one in the top 15**), 247268795 (+13), 6286959807, 6276925357, cluster_448043476_6279109331 (~+12 each). Full list: top_junctions_LSRT_vs_p500.csv. Positives sum to +1056 s and negatives to -1079 s over 20 seeds: the differences are symmetric and mostly single-event, i.e. noise-like.
- Signalised vs not: summed over seeds, signalised junctions LSRT-p500 = -73 s (LSRT better), unsignalised = +50 s. The biggest LSRT gains vs p500 are at signalised clusters (321520855_321521701, 1839655971_1839655991: -26 s each).
- Mid-edge +5.8 s/run (sum +116 s): concentrated in a few edges in seeds 23 (445835813, +25), 29 (-229580790#0 +23, 1385781209#0 +19), 2 (316797103#2 +15), 19 (-604652713#18/#20, 670276609, +11 to +13 each). Offsetting gains exist (seed 6 190238168#0 -10). 2 of 12 worst edges start at a signal (discharge of a queue).

### 3. At signals
- Signals passed: LSRT 169 visits (8.4 per run), p500 157. Takeover (first join) happened before the ambulance reached the 150 m mark in 169/169 LSRT visits (median lead 20 s before the 150 m mark); p500: 149/157 (4 visits never taken, lead 27 s).
- Per-visit loss in the last 150 m: LSRT mean 0.9 s, median 0.3 s, max 17.8 s; only **1 of 169** visits had a stop, 22 of 169 lost >= 2 s. p500: 27 of 157 lost >= 2 s, 4 stopped visits, 8 lost >= 5 s. regular: 41 stopped visits, 46 lost >= 5 s.
- Paired on the same seed and same signal (155 pairs): summed loss LSRT 149 s vs p500 193 s; stop time 6 s vs 32 s. LSRT worse (>=5 s vs <2 s) in **1** pair (seed 29, GS_12997198858: 5.4 s, minimum speed 2.1 m/s, lead 22 s, ring 0, so a route junction, not a ring) and better in 4 pairs (seed 6 two, seed 23, seed 29).
- Conclusion: LSRT does not lose time at signals relative to p500; the total remaining signal-approach loss is about 11 s/run (4 s on the excess measure).

### 4. Where the stops really are
- LSRT has 65 stop events (v<0.1 m/s) in 20 runs; 22 last >=20 s and make up 69 s of the 81 s/run. The top 5 events are 44% and the top 10 are 61% of all stopped time. Biggest: seed 23 193 s (edge 445835813, t=2037), seed 33 167 s (edge 229976343), seed 30 164 s (edge 30003408#1), seed 23 118 s (edge 465617657). Stops >= 15 s at non-signal junctions: 26 events, 1445 s, 13 of them on a minor-priority approach (ambulance has to find a gap), only 3 have a signal within 300 m downstream.
- These are the same places in every arm: 27 of 38 LSRT stops >= 5 s have a >=5 s stop on the same edge in the same seed under p500; several are identical to the second (seed 23 edge 465617657, t=1321, 118 s in LSRT, p500 and regular; seed 30 edge 30003408#1 164 / 159 / 140 s; seed 33 177629068#0 in all three). So they are caused by background traffic or right of way, not by the controllers. Edge 465617657 (minor road, ~2 km from the next signal) alone has 10 stop events (366 s) in seed 23 and 6 (158 s) in seed 6.

### 5. Live routes (n=20 each, runs not paired because routes differ more: Jaccard 0.70)
- Same pattern: LSRT_live signal-approach loss 7 s/run (regular_live 77), so signals are solved there too (stops at signals 0). Remaining loss is again unsignalised approach 130 s (58%) and mid-edge 84 s (38%).
- Live replanning cuts stopped time (LSRT 81 -> 26 s/run) and loss (282 -> 223) but trips are not shorter: mean trace time 1271 s vs 1208 s static (median LSRT_live - p500_live +2.5 s, CI not computed; seed 25 +970 s is an outlier). LSRT_live vs p500_live: loss -13 s/run, stopped -21 s/run, trip +26 s (mean), worse in 12/20 seeds. No evidence that LSRT_live beats p500_live.
- Long stops >= 15 s at non-signal junctions: LSRT_live 11 events (399 s), p500_live 9 (769 s) -> routing avoids many hotspots, at the cost of longer paths.

### 6. Other arms (trip time, paired, n=20): LSRT - LSRTEQ mean +20.8 s, CI [+1.6, +53] but median 0; LSRT - LSR mean -26 s, CI [-103, +27]. Adding E and Q to LSRT may help a little (a lead, not proof).

## HYPOTHESES (not tested)
- H1. The long stops at unsignalised junctions are a queue (leader car) rather than a right-of-way wait. Evidence for: 45% of stops end within 8 m of the stop line, but stops at 35-65 m before the line (edge 465617657, seed 23, a creeping sequence 64, 56, 49, 41, 34 m) look like queue creep. No leader data is logged, so untested.
- H2. Ring-junction greens push extra traffic onto route edges ahead of the ambulance (the ring junction shows green toward the route), producing the mid-edge deficit vs p500 (+5.8 s/run). Not tested; no per-edge flow in this analysis.
- H3. Some of the unsignalised stops are induced by signals 2+ junctions away (spillback); only 3 of 26 long stops had a signal within 300 m downstream, so this is minor.

## RANKED IMPROVEMENT IDEAS (seconds = upper bound = the loss in that category, mean per run, n=20)
1. **Stop treating signals as the problem; target unsignalised junction stops and queues.** Ceiling: 73 s/run stopped (172 s loss, 56 s excess) at unsignalised approaches, 91% of all stopped time. Concrete options: (a) log leader / foe vehicles at the 26 long stops to learn if it is a queue or a gap-wait (settles H1); (b) route cost with a penalty for known minor-priority approaches and for edges that stopped the ambulance (seeds 23, 33, 30 hotspots); (c) bubble3 already has a queue count Q; extend it to non-signal junctions upstream of the route (hold the nearest upstream signal green to flush the queue ahead of the ambulance, not only at the signals it must cross). Realistic gain is a fraction of the ceiling; unknown until H1 is tested.
2. **Mid-edge: stop making it worse than p500.** Ceiling 43 s excess (97 s loss), measured gap to p500 +5.8 s/run (sum +116 s over 20 seeds, 4 seeds carry it). Test H2 by logging the number of cars on route edges between the ambulance and the next signal, with and without ring greens; limit the ring greens that feed the route (R already caps rings at 35 s; try dropping the "from route-side" green on ring junctions whose outflow goes onto the route edge). Up to ~6 s/run.
3. **Use the live-routing lever, and make it pay.** LSRT_live cuts stopped time by 55 s/run (81 -> 26) but loses 63 s to a longer path. A cost with a higher detour penalty, or replanning only when a stop is predicted (leader speed < 2 m/s ahead) rather than every step, could keep the stop savings without the detour. Ceiling: about 55 s/run of stopped time, net gain unknown.
4. **Earlier / ETA-aware takeover for the few delayed signal visits.** Ceiling: 11 s/run total signal-approach loss (4 s excess). Median lead is 20 s vs p500's 27 s; there are 22/169 visits with >= 2 s loss and 1 stop. Worth only a few seconds; low priority. E/Q in the LSRTEQ arm is 21 s faster on average (CI [1.6, 53]), consistent with this.
5. Do not chase seed-level differences vs p500: LSRT-p500 per seed sd 87 s, CI [-39, +32]; any claim of "better/worse than p500" needs more seeds (to detect a 10 s mean with sd 87 s you need about 290 seeds) or a variance-reduced design (identical route, same demand seed, common random numbers).

## Honest summary
LSRT is as fast as p500 (CI wide) and recovers about 90% of the signal delay of the regular program. What is left to gain is not at signals but at unsignalised junctions (stopped 73 s/run) and in mid-edge traffic (about 43 s excess). Those losses are the same in every arm in the same places, so they are exogenous to the controller as written.
