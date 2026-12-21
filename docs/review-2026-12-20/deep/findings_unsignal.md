# What happens to the ambulance away from signals (LSRT), and what a controller could do

Data: 20 seeds (1 2 3 4 6 9 13 15 16 18 19 20 22 23 24 25 26 29 30 33), arms static LSRT (`b3/bubble3_LSRT`), static p500/regular (`ns20`),
live LSRT / p500 / regular (`live3`, `dyn20`). LSRT runs are complete in all 20 seeds. Truncated fcd (not LSRT): static regular s15, live regular s30, live p500 s25 (used as far as they go; their per-run means divide by 20 so they are slight undercounts, LSRT is unaffected).
"Stopped" = ambulance speed < 2 m/s. An "event" = a run of consecutive stopped seconds (events >= 3 s analysed).
Scripts: `parse.py -> analyze.py -> s2..s6.py, locs.py, causes.py, classify.py, charts.py`. Tables: `slow_events.csv`, `events_classified.csv`,
`locations_all.csv`, `top20_static_LSRT.csv`, `top20_live_LSRT.csv`, `big_events_cause.csv`, `live_vs_static_routes.csv`.
Charts: `chart1_stopped_by_location.png`, `chart2_top_locations.png`, `chart3_per_seed_tail.png`.

## A. Measured facts

**A1. How much, and where (static LSRT, mean per run, 20 seeds)**
- Trip takes ~1208 s. Edge-lane time loss (vs limit x 1.15) ~239 s/run: 87 s while stopped (<15% of speed), 22 s crawling, 103 s moving at 50-85% of target speed, 27 s near free flow. So only ~36% of the loss is real stops; ~43% is "driving, but slower than the limit".
- Stopped seconds: **96 s/run** (1925 s over 20 seeds, 79 events). By location class: approach to an unsignalised junction (<=40 m before it) 60 s; queue mid-edge 25 s; inside an unsignalised junction 9 s; just after a junction 1 s; signal approach 0.7 s; signal junction 0 s; route start 0.4 s; route end 0.
- Every non-signal stop is at a `priority` junction (SUMO type). Zero seconds at right_before_left, zipper or all-way-stop junctions. Lane-merge / just-after-junction stops are ~1 s/run: lane-change failure is not a visible cause.
- Compare arms (stopped s/run): static regular 172, p500 97, LSRT 96. LSRT and p500 are the same away from signals (as expected: signals are solved, the rest is untouched). Regular's extra ~75 s is at signals (70 + 19 s).
- Same picture live: regular 116, p500 56, LSRT 44.

**A2. It is a heavy tail, not a chronic loss**
- Static LSRT: 18 events >= 30 s hold 1525 of 1925 stopped seconds (79%). Only 8 of 20 seeds have such an event. Median seed has 28.5 s stopped, mean 96 s. Seed 23 alone is 676 s, s33 412, s6 234, s30 177.
- Top junctions are seed-specific: 247268795 (622 s, 2 seeds: s23, s6), 1831025655 (229, s23), 170703030 (180, s33), cluster_1839677224_506936801 (176, s33), 1848443671 (168, s30), cluster_293900281_3815654738 (160, 4 seeds: s22, s25, s29, s33, the only repeating one). Full top 20 in `top20_static_LSRT.csv`. Routes differ per seed, so "same place in many seeds" is rare: only the cluster_2939.. junction repeats.

**A3. Causes (classified from the ambulance trace, the net's link state, and the 5-min per-edge speed/occupancy of all cars)**
Static LSRT, stopped s/run (share of the 96 s):
| cause | s/run | share | evidence |
|---|---|---|---|
| queue on a minor-road approach, ambulance route has a `m` (yield) link onto the major road | 49.3 | 51% | edge itself at 1-13% of free speed, occupancy 10-56%, next edges free (rel speed ~0.9). 17 of 27 events >= 10 s. 622 s of it = junction 247268795 (edge 465617657, s6 and s23) |
| downstream spillback from a SIGNAL <= 300 m ahead | 20.2 | 21% | ambulance has a major-road (`M`) link and sits at the stop line (median dist to end 0-14 m); the next edge is jammed (rel speed 0.02-0.09). 403 s, only seeds 23 and 30 (+ small in s6) |
| downstream jam, no signal within 300 m | 16.4 | 17% | `M` link, next edge jammed |
| inside an unsignalised junction (crossing) | 6.8 | 7% | 10 events, max 32 s |
| queue, exit free, other | 2.1 | 2% | |
- In 87% of the seconds of >= 10 s stops (1447 of 1656 s) the ambulance is more than 2 m behind the stop line, i.e. in a queue behind other cars, not first in line. Only 209 s (13%) are "first in line, waiting for the junction". 51% of those long-stop seconds are on one-lane edges, 49% on 2-4 lane edges.
- The big signal-spillback stops are NOT "signal not yet taken over": in all 6 events bubble had already `join`ed that signal before the stop (s30: joined 2052, ambulance stopped 2076-2244 at 67 m from the stop line, signal released 2275; s23: joined 1909, stopped 1994-2230 at 204 m). So earlier takeover is not what is missing there.
- Two of the biggest stops end with a SUMO teleport of a blocker: s30 (167 s, `jam` teleport at 2230, ambulance moves at 2244) and s33 (172 s, `jam` teleport at 2143, moves 2153). These are 339 s = 18% of static LSRT stopped time. They look like gridlock that only SUMO's time-to-teleport (default 300 s wait) resolves.

**A4. Ambulance settings (read from code, `centar/scenario.py`, `control.py`, `ambulance.rou.xml`)**
- vType `amb`: vClass emergency, speedFactor 1.15, speedDev 0, `has.bluelight.device=true`, rerouting device off.
- Bluelight IS on: `--lateral-resolution 0.8` (sublane model), `--device.bluelight.reactiondist 25`, `--device.bluelight.mingapfactor 0.5`. The code comment says 150 m reactiondist made SUMO 1.28 crash in ~40% of runs (`docs/research/crash-investigation.md`), hence 25 m.
- NOT set anywhere: `jmIgnoreFoeProb`, `jmIgnoreJunctionFoeProb`, `jmIgnoreFoeSpeed`, `impatience`, `minGapLat`, `jmCrossingGap`. These are real vType attributes (found in `sumo/data/xsd/types/route.xsd` inside the venv). The ambulance is a normal-priority driver at junctions apart from the rescue-lane effect.
- TraCI calls the controllers use today: only traffic-light and ambulance read calls and `setRoute` (no car manipulation). Calls that exist in the installed `traci/_vehicle.py` and are unused: `slowDown`, `openGap`, `changeLane`, `setSpeed`, `setSpeedMode`, `setLaneChangeMode`, `setStop`, `setVia`.
- I could not find SUMO's written description of the jm* parameters inside the venv (only names). What I say below on their effect comes from memory of the SUMO docs and is marked hypothesis.

**A5. Live routes**
- Live replanning gives a different route in every seed (route overlap with static 0.18-0.80, mean length 13.2 km static vs 14.8 km live).
- Stopped seconds drop 96 -> 44 s/run (static -> live), but trip duration is **worse by 63 s mean (24.5 median); live is faster in only 7 of 20 seeds**. Examples: s23 static 1430 -> live 1147 s (-283 s, stopped 676 -> 18 s), s33 -154 s, s20 -151 s; but s22 +436 s, s24 +306 s, s4 +241 s.
- The cause mix shifts: yield-queue 49 -> 8 s/run, spillback-from-signal 20 -> 5, but "inside unsignalised junction" rises 7 -> 15 s/run and some new long stops appear (s22: 105 s at 6538354046, s33: 193 s at 172096860). Same big picture: one or two long stops per bad seed; the heavy-tail shape stays (8 events >= 30 s = 64% of the live stopped time).

**A6. The bigger, steady loss is NOT stops (script `slowband.py`, `moving_loss_split.csv`)**
Loss while moving (v >= 2 m/s) vs limit x 1.15, s/run, static LSRT [live]: 184 [184] s/run, i.e. about twice the stopped time (96 [44]).
- last 50 m before an unsignalised junction (slowing for turn / yield / queue): 62 [64]
- mid-edge, edge traffic flowing (edge rel speed >= 0.7): 62 [56]; 77% of it on 1-lane edges (47 s/run), 14% on 2-lane, 9% on 3+
- inside junctions (turn / crossing, loss vs the approach edge limit): 32 [35]
- first 25 m after a junction (re-accelerating): 20 [26]
- mid-edge, dense/slow cars: 9 [3]
Mid-edge moving seconds (537 s/run): 330 s are at >= 1.05 x limit, 166 s at 0.5-0.95 x limit, only 32 s at 0.95-1.05 x limit. So the loss is spread over many mild slow-downs, not a sharp "stuck behind a limit-speed car" peak. Part is unavoidable (turn speeds, accelerating after each of ~100+ junctions); how much is queued-behind-a-car cannot be separated without a leader trace (no per-car data). Hypothesis H5 below.
Duration check: `tripinfo.xml` amb0 duration agrees with fcd (s4 774/1015, s22 1271/1707, s23 1431/1148 static/live), so the +63 s live figure stands.

## B. Hypotheses (not proven by the data)
- H1: The yield queues form because cars ahead of the ambulance wait for a gap on the major road, and no one creates a gap. Supported by the geometry and speeds, but I have no per-car trace, so who blocks whom at each moment is inferred (5-minute edge averages).
- H2: In the signal-spillback stops bubble already held the signal, yet the queue did not clear. Possible reasons: the phase held is not the one feeding the blocked exit, the queue is longer than a green can drain, or there is gridlock further on. `signals.csv` only has trigger/join/leave events, so I cannot see phases. This needs one diagnostic re-run (log phase + queue length per second).
- H3: Bluelight rescue lane does not help in these queues because most stops are on one-lane edges, or the cars ahead are themselves blocked (they have nowhere to move). Not tested.
- H5: A good part of the 184 s/run moving loss is the ambulance following slower cars, mostly on 1-lane edges where the rescue lane cannot open. Not proven: there is no leader data, and the speed histogram does not show a clear following peak. Test: log `getLeader` for the ambulance each second in one run.
- H4: Two of the largest stops being cleared by teleport suggests part of the tail is a SUMO gridlock artefact of a 20k-car demand, not realistic traffic.

## C. Ranked ideas (static-LSRT numbers; live in brackets). Ranked by evidence quality x seconds, not by seconds alone
1. **Gap creation for the minor-road queue ("virtual priority"): when the ambulance is queued on an `m` link, `openGap` / `slowDown` the few major-road vehicles approaching that junction for ~10-20 s.** Evidence: yield queues = 49 s/run (51% of stopped time), 622 s at junction 247268795 alone. Upper bound ~49 s/run; realistic maybe 30-50% because the ambulance is behind a queue (87% of long stops) that must also cross. Realism medium: needs the foe list (not in the current code) and a connected-vehicle assumption. Risk to cars: small delay for the major road; collision risk untested (see the bluelight crash note). Caveat: concentrated in 2 seeds for the top junction, so the mean gain is lumpy.
2. **Diagnose the "signal already joined, queue ahead not flushed" cases (20 s/run, only s23, s30 big).** Upper bound 20 s/run. First step is cheap: re-run s23 and s30 with per-second phase and queue-length logging, then decide if bubble should hold the exit-feeding phase longer or hold upstream feeders. In all 6 events bubble had already joined, so "trigger earlier" is not the fix. Realism high for the diagnosis, cure unknown. Risk: longer holds in a jammed area.
3. **Make room when following (moving loss 62 s/run mid-edge, 77% on 1-lane roads; 62 s/run in the last 50 m before junctions).** Untested family: `changeLane`/`slowDown` on the leader, longer bluelight `reactiondist`, or opposite-lane overtaking (`lcOpposite`, a name present in the venv; I did not check whether newskopje has opposite lanes: `grep` for `neighbor`/`opposite` in the net found none). Upper bound cannot be read from the data; H5 must be tested first with leader logging. Realism medium-low (overtaking on 1-lane urban roads), risk to cars real. A longer `reactiondist` was lowered from 150 m to 25 m because SUMO crashed in ~40% of runs, so any increase needs a crash test.
4. **Route cost that penalises `m` links / jammed edges (untested variant).** The only evidence is negative or mixed: live replanning cuts stops 96 -> 44 s/run but trips are +63 s longer on average and faster in only 7 of 20 seeds. A smaller penalty (only when live speed on the edge is low, e.g. edge rel speed < 0.3) might keep the win in s23 (-283 s) without the long detours of s22/s24 (+436/+306 s). Realism high, risk to cars none. Not a signal result.
5. **Emergency privilege for the ambulance itself: raise `jmIgnoreFoeProb` / `jmIgnoreJunctionFoeProb` above 0 (and/or raise `impatience`; I believe default is 0 and higher is more aggressive, unverified in the venv).** Upper bound only 13% of long-stop seconds (209 s = ~10 s/run) plus ~7 s/run inside junctions, because 87% of long stops are behind cars, not first in line. Hypothesis about the parameter effect (from memory of SUMO docs). Realism: modelling choice. Risk: collisions.
6. **Not worth it:** lane-merge help (~1 s/run), route start/end (0.4 s), right_before_left/zipper handling (0 s), more signal-side approach work (0.7 s/run left).

Worth stating in the thesis: the "unsignalised" loss is mostly 18 long episodes (>= 30 s) in 8 of 20 seeds, not a steady cost. The median seed loses ~28 s to stops under LSRT, so the controller is already near the floor in most runs; the average (96 s) is carried by a few jams.

## D. Caveats
- Cause labels use 5-minute edge averages from all cars (rel speed < 0.4 = jammed), not per-second car traces. Class sums are solid; the label of a single event can be wrong.
- Stopped seconds are not the same as seconds recoverable: after a stop the ambulance still needs to accelerate, and removing one jam can lead into the next.
- Seed-specific events: the top 20 locations are mostly n = 1 seed. Only cluster_293900281_3815654738 repeats (4 seeds static, 3 live, 160 s / 75 s).
- Seeds are paired by demand, but routes and traffic diverge chaotically after a few seconds, so single-seed differences are noise (see static vs live per seed).
