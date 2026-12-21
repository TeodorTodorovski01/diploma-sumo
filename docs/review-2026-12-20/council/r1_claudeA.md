# Round 1: Claude-A (traffic engineer and simulation methodologist)

All numbers come from my own read-only re-parse of the 20 seeds: the static LSRT, live LSRT, p500, p500_live, regular and regular_live traces, the net through sumolib, and the regular-arm edgedata.
Scripts and tables are in `claudeA_work/`: `prep.py passes.py fill.py route.py reg.py gate.py far.py`, plus `q1_routes.csv` (per seed, per penalty) and `gating_events.csv` (per stop event).
**Validation:**
- With P=0 my router reproduces the actual static route in 20/20 seeds.
- My pass-level stopped total, 96.2 s/run, matches findings_unsignal (96).

**Caveat:** this is accounting on traces that already ran. A rerouted ambulance changes the traffic around it, so every estimate below still has to be checked in SUMO.

## Question 1: signal-preferring routing. Verdict: no, it does not pay (0 ± 15 s). Do not build it as a chapter.

**Cost per pass in static LSRT (by junction pass, time lost compared with free flow at 1.15 × the limit):**

| pass class | passes/run | stopped s/pass | loss s/pass |
|---|---|---|---|
| signal (taken over) | 9.7 | 0.07 | 1.3 |
| unsignalised, major `M` | 90.9 | 0.47 | 2.0 |
| unsignalised, left turn off the major road (`m`) | 10.4 | 1.2 | 3.3 |
| unsignalised, minor approach (`m`) | 4.0 | 10.0 | 12.8 (median 1.3) |

- 57 of the 68 minor-approach passes had **zero** stop.
- **Two junctions make up 782 of the 812 s** of minor-approach stops:
  - 247268795: 622 s in s6 and s23. Both passes there stopped.
  - cluster_293900281_3815654738: 160 s, with a stop in 4 of its 5 passes.
- Leave those two out and a minor approach costs **2.6 s against 2.0 s for a major pass**. So the data supports a penalty of about 1 to 3 s per minor approach, not 10 to 40 s.

**Penalised routes** (Dijkstra on free-flow time + P for each minor approach; `q1_routes.csv`):

| P | km longer | free-flow s | signals | minor appr. | ex-ante net s [95% bootstrap] | ex-post net (median) | seeds better/worse |
|---|---|---|---|---|---|---|---|
| 10 | +0.07 | +4.5 | +1.9 | -1.7 | **+7.3 [-0.7, +15.7]** | +7.0 (-1.6) | 5/10 |
| 20 | +0.20 | +12.4 | +2.5 | -2.2 | +3.8 [-5.2, +13.8] | +0.1 (-5.2) | 6/11 |
| 40 | +0.65 | +24.1 | +2.8 | -2.6 | -12.1 [-29, +3] | -16.9 | 6/11 |
| 100 | +0.82 | +43.8 | +2.0 | -2.9 | -39.7 [-61, -19] | -41.3 | 5/13 |

How the two net columns are computed:
- **Ex-ante** (the main number): the expected cost of the passes the route drops minus the expected cost of the passes it adds, with costs pooled leave-one-seed-out, minus the change in free-flow time.
- **Ex-post**: the dropped passes' actual cost in that seed, used instead of the expected one.

The ex-ante number at P=10 is still optimistic: the class mean credits each dropped minor approach with the inflated hotspot cost.

Leaving out the teleport-artefact seeds s30 and s33, P=10 is +6 s ex-ante and -1 s ex-post. The positive ex-post means come from luck: s30 (+174 s) and s33 (+97 s) only avoid **teleport-resolved jams at `M` links**, not minor approaches.

Penalising left turns off the major road as well (m+turn) makes it worse: -1 s at P=10, and -31 s at P=40.

**Why it fails:**
1. **The biggest single loss cannot be avoided this way.** Junction 247268795 (622 s, about a third of all stopped time) stays on the route at every P up to 100. In s23 none of its 429 s goes away, and in s6 only 5 of 193 s.
   - Only a congestion-weighted router avoids it (historical car travel times, signals costed at free flow). That router adds 3.7 to 8 km, comes out -58 s [-94, -26] ex-ante overall, and adds 1.4 km on average.
   - Routing on car travel times *including* signal waits is worse still: -135 s, because it runs away from signals the controller already clears (6.7 fewer signals).
2. **Outside the hotspots, a minor approach is barely worse than a major pass.** The regression's +15 s per minor pass is hotspot-driven and confounded by route choice, so do not quote it.
3. **Why live replanning loses** (this is the mechanism to cite): it cuts delay over free flow from 394 to 351 s (-43 s), but adds +106 s of free-flow time (+1.67 km).

**Car cost:** P=10 adds about 1.9 route signals per run. At about 91 signal-seconds per route takeover (885 / 9.7, i.e. 35 s route hold plus about 1.8 rings of about 28 s), that is about +170 signal-s/run (+19%). Holds of 35 s or less show no detectable car cost (CI includes 0), so this cost is real red time but cannot be measured.

**Honest test, if you run it at all:**
- Arms: LSRT, LSRT+P10, LSRT+P3, all with routes fixed up front.
- Seeds: 20, crossed with the departure-time jitter of idea 5.
- Primary metric: paired trip time. Secondary: km, signal-seconds, teleports.
- Pass: CI excludes 0 at 10 s or more. Report s30/s33 both with and without.

My prediction is a null result. That is worth one sentence in the thesis: "route choice cannot substitute for junction control; the loss is concentrated in 2 structural bottlenecks."

## Required extra idea 2: gating or perimeter control around an unsignalised bottleneck (data; `gating_events.csv`)

I took the 56 static LSRT stop events and searched the net backwards from each junction along every conflicting approach for the first traffic-light node, and forwards along the ambulance's route.

| cause (s/run) | at least 1 upstream signal ≤300 m | every conflicting branch gated | downstream signal ≤300 m |
|---|---|---|---|
| yield queue, 49.3 | 8.2 | **0.2** | 1.6 |
| spillback from a signal, 20.1 | 0.2 | 0 | 20.1 (bubble had *already* taken it over in 6/6 events) |
| jam with no signal near, 16.4 | 3.3 | 0 | 0 |
| inside the junction, 6.8 | 3.4 | 1.5 | 1.9 |

- **247268795** is a 2-in merge: a 1-lane priority-5 minor road joins a 2-lane priority-10 road. There is **no signal within 2.5 km upstream** on the major road.
- On cluster_2939, the major branch has no signal within 2.5 km. Its nearest feeders on the other branches are 674 to 933 m away, which is **49 to 79 s of free-flow lead plus the queue clearing**. That means holds over 60 s, the range linked to about +13.7 halting cars per held signal.
- Where a signal is near (cluster_1839677224: 16 m and 157 m; 6275293489: 35 m), the lead is 1 to 11 s, which is easy.
- **The "drain downstream" half is what bubble already does and failed at**: in all 6 spillback events the signal was already held.

**Verdict:** at most about 10 s/run upper bound, about 2.5 s/run realistic, and it is the costliest for cars. Gap creation at the vehicle level (idea 2 below) does more, because it needs no nearby signal.

## Question 2: ideas

**1. Standby emergency signal at recurrent bottlenecks (NEW).**
- **Mechanism:** turn the hotspot priority junctions into signals with `netconvert --tls.set`, with the default program `off` (SUMO yields as a priority junction). When the ambulance's ETA is 20 s or less, switch with `trafficlight.setProgram` to a 2-phase program: red for the major road, green for the ambulance's approach. Sized by queue: lead = 2 s + 2 s × the queued cars ahead of the ambulance.
- **Real precedent:** fire-station signals and emergency hybrid beacons, dark in normal operation.
- **Choosing junctions:** leave-one-seed-out. A junction qualifies if it stopped the ambulance at least 30 s in another seed. That gives 247268795 and cluster_2939.
- **Evidence:** every pass at 247268795 stopped (2/2), and 4 of 5 at cluster_2939. Together 782 s = **39 s/run**. Live routing avoids 247268795 completely, which is why s23 live is 283 s faster.
- **At stake:** 39 s/run upper bound, about 20 to 25 s realistic (the 1-lane queue still has to drain). It is lumpy: 6 of 20 seeds.
- **Car cost:** a major road held red for about 20 to 40 s once per trip.
- **Credibility:** high.
- **Test:** LSRT against LSRT+standby, 20 seeds × jitter. Pass: stopped time at those nodes falls at least 50%, and trip CI excludes 0.

**2. Gap creation, run as the V2X / C-ITS EVA arm (required; merges C and A).**
Responses of equipped and compliant cars, after a reaction delay of 2 or 5 s:
- (a) Cars on the route within D = 300 m on **multi-lane** edges: `changeLane` toward the curb lane.
- (b) Cars on 1-lane edges: `changeSublane` toward the curb plus `slowDown` (the sublane model with 0.8 m is already on). This needs crash testing: bluelight with 150 m crashed 40% of runs.
- (c) **Hold-back:** cars on the conflicting approaches of the next unsignalised junction within the ambulance ETA + 10 s: `slowDown` / `openGap` to stop before the junction.

Evidence and expectations:
- 87% of long-stop seconds are spent queued and about half are on 1-lane edges, so pull-aside cannot open space there. **The lever for the biggest bucket (yield 49 s/run) is (c).**
- A gap only opens if *every* foe car in the window responds, so the effect scales roughly as (penetration × compliance)^k with k ≥ 2: expect almost nothing at 25%.
- The signal-broadcast variant only acts on the 20 s/run spillback bucket (stops at signals are 0.7 s/run).
- **At stake:** 49 + 20 s upper bound; 15 to 30 s realistic at 100/100.
- **Car cost:** major-road delay, which must be logged per junction.
- **Credibility:** medium. It is imposed cooperative behaviour, so label it that way.
- **Test:** penetration 0/25/50/100 × compliance 50/100 × reaction 2/5 s, with SUMO collision and teleport counts as guardrails.

**3. Exit-capacity guard for the held signal (spillback 20 s/run, s23 and s30).**
- **Mechanism:** while a route signal is held, also put red (ring) on the *other* approaches of the next signal downstream, so the exit link empties. First, log per-second phase and `lane.getLastStepHaltingNumber` once for s23 and s30.
- **At stake:** 20 s upper bound, 5 s realistic. Part of it is a teleport artefact (s30).
- **Credibility:** high.

**4. Hold-cap correctness (F).**
- **Mechanism:** remember the ring each signal joined at, so a signal promoted to the route keeps the 35 s cap, and add a 60 s hard release.
- **Evidence:** 2 holds of 360 s in s23.
- **At stake:** about 0 s of ambulance time; it is a car-cost and integrity fix.
- **Credibility:** high.
- **Pass:** no hold over 60 s, trip not worse.

**5. Departure-time jitter as replication (NEW, method).**
- **Mechanism:** run each seed with the ambulance departing at 900 + {0, 15, …, 135} s. That gives 200 paired (seed, jitter) units from 20 demand files, and the arms are paired on them.
- **Evidence:** the tail is coincidence. 18 events of 30 s or more make up 79% of stopped time, in only 8 seeds. The paired SD is 87 s, so 10 s needs about 290 units, and jitter delivers them without new demand.
- Report the median and a trimmed mean, plus the per-node stop rate. Flag teleport-resolved events.
- **Credibility:** high. Cost: CPU only.

**6. Hotspot-only route avoidance, with a detour cap (a fallback to idea 1).**
- **Mechanism:** a static route with a penalty only on the leave-one-seed-out hotspot approaches, accepted only if the detour is under 1 km.
- **Evidence from my runs:** s6 and s23 cannot escape 247268795 for less than +3.7 km. So expect a gain only for cluster_2939 (s29: +97 s ex-post, -9 s ex-ante).
- **Credibility:** high. Expected value: about 0 to 5 s/run. Put it in the thesis as the counterfactual that shows idea 1 is needed.
