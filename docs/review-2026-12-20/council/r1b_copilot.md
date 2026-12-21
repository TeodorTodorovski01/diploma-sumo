I’m tracing the new sections against the actual CSV evidence, then will keep the final to the requested two-format evaluation.

## 1. Connected-car / V2X emergency warning

**Mechanism:**  
At 200–500 m (roughly 20–30 s) before the ambulance reaches an unsignalised junction or takeover signal, warn equipped vehicles and/or queued traffic. Compliant cars would change lane aside, open a gap, hold back before entering the junction, or reduce speed; unequipped cars remain unchanged. In SUMO, model this with `changeLane()`, `slowDown()`, `openGap()`, `setSpeed()`, or a temporary lane-change-mode change, applied to vehicles found via `getNeighbors`/leader APIs. Use this only to create a safe, bounded response—not direct teleporting or forced route changes.

**Evidence:**  
- Yield-queue loss: **49 s/run** (51% of stopped time).
- Downstream spillback: **20 s/run** (21%).
- Only **13%** of long-stop seconds are first in line; **87%** involve queued followers.
- **51%** of those long-stop seconds occur on one-lane edges, where leaving a lane aside may be physically impossible.
- Signal approach loss is already only **11 s/run**; 169/169 LSRT signal visits were taken over.

**Seconds at stake:**  
- Upper bound: roughly 69 s/run if yield queues and spillbacks are both removed.
- Realistic: **10–25 s/run**; likely lower because 87% of stops involve a queue rather than one waiting driver.

**Car-cost risk:**  
Moderate. Pull-over instructions can add lane-change conflicts, following-vehicle delays, and queue spillback elsewhere. Warning drivers 20–30 s early may help, but compliance is uncertain. A guard should limit intervention to <=300 m of the junction and only while the ambulance is approaching.

**Credibility:**  
Medium-low for total thesis impact. The C-ITS concept is credible, but the evidence has no leader traces or real human-compliance data. SUMO compliance, legal maneuver acceptance, and crash risk are not established.

**Test design:**  
Baseline LSRT versus V2X-only and V2X + LSRT, with penetration sweeps **0/25/50/75/100%** and compliance sweeps **25/50/80%**. Pair all 20 seeds, and pilot 290 seeds if detecting a 10 s mean is required. Metrics: ambulance stopped seconds/trip time, queue length, car mean delay, halting vehicles, lane-change conflicts, and teleports. Pass: >10 s mean ambulance saving and no >5 additional mean halting cars/run.

## 2. Gating/perimeter control

**Mechanism:**  
When an approaching ambulance is within a threshold of a blocked priority junction, red outflow-conflicting or upstream major approaches and force downstream exits to green until the queue drains. Implement this with existing `setRedYellowGreenState()` and queue/occupation/ETA checks. Apply upstream red only in a narrow action zone and release on queue clearance or a hard 30–60 s cap.

**Evidence:**  
- Yield queues: **49 s/run**.
- Downstream signal spillback: **20 s/run**.
- Static top-20 locations contain approximately **four** priority/signal locations with a signal <=300 m downstream or at the stop location: 1831025655 (229 s), 1848443671 (168 s), 480882513 (22 s), and 12540075726/2458479663 (14 s).
- Those locations sum to **433 stopped seconds**; the top 20 sum to **1,866 s**, so only about **23%** of top-location time is currently near a signal.
- The **300 m signal distance** implies roughly **20 s at 50 km/h** and **30–40 s at slower approach speeds**.

**Seconds at stake:**  
- Upper bound: **20 s/run** for explicitly classified downstream-signal spillback.
- A successful yield-gating variant could address part of the additional **49 s/run**, but evidence is weak unless the nearby signal controls the conflicting feeder.
- Realistic: **5–15 s/run** near signals, with gains concentrated in seeds 23 and 30.

**Car-cost risk:**  
High at corridor scale. Red upstream approaches can build reciprocal queues and spill back into adjacent intersections; downstream green can attract additional traffic. It is only defensible with short holds and a release rule.

**Credibility:**  
Medium. The spillback mechanism is measured, but all 6 recorded signal-spillback events occurred after bubble had already joined the signal. Gating upstream feeders or the correct exit phase, rather than simply taking over one route signal, is plausible but unvalidated.

**Test design:**  
Arms: LSRT baseline; downstream-exit green only; upstream conflicting red only; full ring/gating; each plus V2X. 20 paired seeds, expanded to 290 if 10 s detection is intended. Log traffic-light phase and lane queue length each second. Pass: >=10 s stopped-time reduction, no >5 s mean car delay or >5 additional halting cars/run, and no corridor-wide queue spillback >300 m.

