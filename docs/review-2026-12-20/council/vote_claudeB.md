# Vote: Claude-B

| ID | gain 0-10 | credibility 0-10 | car-safety 0-10 | one-line reason |
|---|---|---|---|---|
| P | 8 | 10 | 9 | Bugs are verified in the code and data: 346, 360 and 362 s holds, uncapped route holds, red on the route's own approach. Must be the gen-4 baseline. |
| S | 8 | 10 | 9 | Without min-green, ped clearance and all-red, no examiner or TMC accepts the absolute numbers. Applies to all arms, so the comparison stays fair. |
| B | 1 | 4 | 5 | 99% of the bucket is s23+s30. s30 was green for 150 s or more and only a teleport ended it; s23 is mislabelled (the jam is upstream of the held signal). |
| C | 3 | 5 | 5 | Only with 4 cars or fewer ahead. Otherwise it is a 30-40 s virtual red, so build E instead and call it what it is. |
| M | 4 | 6 | 8 | It matches the geometry of 247268795, but H1 (merge gap vs dense downstream) is unsettled. Cheap and low harm; test it after the diagnostic. |
| E | 6 | 8 | 6 | The honest form of "take over the uncontrolled junction". It targets the 782 s at the two hotspots. Select hotspots out of sample. |
| G | 1 | 3 | 2 | Feeders exist for only 312 of 1852 s at the top-20 junctions (17%); 0.2 s/run is fully gated. These are ring holds in new places, and rings are the s33 gridlock suspect. |
| R1 | 1 | 7 | 7 | Claude-A's routing shows +7 s [-1, +16] at P=10 and ~0 at P=20; it cannot avoid 247268795 for less than +3.7 km. |
| R2 | 3 | 6 | 8 | The only routing variant with headroom: replan only when a stop is predicted, with a 1 km detour budget. |
| V | 3 | 5 | 6 | A sensitivity surface, not a headline. Penetration in MK is about 0% today, and the gain is roughly (pen × compl)². |
| W | 1 | 3 | 6 | Acts only on the 11 s/run left at signals. Flashing amber means "proceed", the opposite message. Fold it into V. |
| L2 | 2 | 7 | 9 | Free and realistic. Small: the blocked exits defeat it in s23. |
| T | 2 | 7 | 8 | Ambulance gain ~0, but it cuts early holds (885 signal-s/run). Run it with P. |
| D | 7 | 9 | 9 | Honesty metric: teleport-resolved gridlock must be its own row; it also stops ring cycling while stuck. |
| X | 9 | 9 | 10 | A regular arm that never runs red inflates every headline saving. It costs one vType attribute. |
| K | 4 | 6 | 8 | A scenario parameter for all arms. It is not a controller result. |
| H | 10 | 10 | 10 | Without departure jitter, frozen set B and better car metrics, no gen-4 effect under about 40 s is detectable. |

TOP3: P,E,H
KILL: G,B,R1

## Where I disagree
- **Gating (G).** Signal-ops and Copilot's r1b rank it high on theory. The network says no. The top hotspot has no signal within 2.5 km. Copilot's "10 of 19 sites, 46.5 s/run" counts *drains*, and the two big drains were already held green without effect. Metering a feeder 300 m away needs 22 s or more of lead plus clearing time, so holds go past 60 s, which is exactly where the car cost shows up.
- **Queue flush (B).** Codex, Copilot, signal-ops and the ITS panel all keep it, citing "6/6 already taken over". That fact is the refutation, not the motivation: the queue did not move under minutes of green. Run the s23/s30 diagnostic, which is also D, and stop there.
- **V2X (V).** Claude-A's 15-30 s at 100/100 is too high. The biggest bucket needs every foe car to comply, and half the stop-seconds are on 1-lane edges. Use it as a sensitivity surface only.
- **E.** It must apply to all arms (p500 too), and hotspots must be chosen on set A and evaluated on set B. Otherwise it is fitted to two seeds.
- **X and S.** They are not optional extras. They come before any gen-4 claim, because the examiner already found that LSRT has a car cost p500 lacks.
