# Vote: Claude-A (traffic engineer and simulation methodologist)

| ID | gain 0-10 | credibility 0-10 | car-safety 0-10 | one-line reason |
|---|---|---|---|---|
| P | 9 | 10 | 9 | 4 confirmed bugs, holds of 346-362 s, no watchdog: nothing else is valid until this is fixed; it becomes the new baseline |
| S | 7 | 9 | 8 | No all-red, min-green or pedestrian clearance means no city would deploy it; apply to every preempting arm so the comparison stays fair |
| B | 2 | 7 | 5 | Refuted where it mattered: s30 was first in line on green for 150 s and only freed by a teleport, and s23 is mislabelled; keep only as a diagnostic |
| C | 4 | 5 | 5 | Long stops are 87% queued; at the hotspot, k=12 cars need a ~32 s gap, which is a virtual red; worth about 5-10 s only with k<=4 |
| M | 5 | 7 | 8 | Fits the 247268795 geometry exactly and costs cars little, but only helps if the merge gap is the bottleneck; past the merge the column is dense in most queue samples |
| E | 6 | 8 | 6 | Aims at the 2 recurring bottlenecks (782 of 812 minor-approach stop-s, 39 s/run ceiling); a real device; frees the downstream space M cannot; pick hotspots leave-one-seed-out |
| G | 1 | 6 | 3 | Data kills it: 0.2 s/run fully gated within 300 m; the hotspot has no signal within 2.5 km; leads of 49-79 s mean holds over 60 s |
| R1 | 1 | 7 | 6 | My offline routes: P=10 gives +7 s [-1,+16], P=20 about 0, P>=40 negative; the hotspot cannot be avoided at any P; +170 signal-s/run |
| R2 | 3 | 6 | 8 | Live routing already avoids 247268795 (s23 -283 s) but loses 106 s in detours; a hysteresis plus detour budget might keep the win; one arm |
| V | 2 | 6 | 6 | Real standard, but Skopje penetration is about 0; the effect scales with (p·c)^k on queues; a sensitivity surface, not a headline |
| W | 1 | 3 | 7 | Acts only on the 11 s/run signal-approach bucket and invents a meaning for a signal aspect; fold it into V as roadside units |
| L2 | 1 | 6 | 8 | No evidence: lane-merge stops are about 1 s/run |
| T | 1 | 7 | 7 | Cuts red time (about 100 signal-s/run); ambulance effect is within noise; a cheap car-side sweep |
| D | 7 | 9 | 9 | 339 s (18% of stopped time) ends in teleports; a pre-registered relabel rule is essential for honesty and can be done offline at no cost |
| X | 9 | 9 | 10 | Without jmDriveAfterRedTime the savings vs regular are inflated; the honest reference arm is a thesis must-have and cheap |
| K | 4 | 6 | 6 | A realism sensitivity case for all arms; not a controller result |
| H | 10 | 10 | 10 | Paired SD 87 s, and 10 s at 80% power needs about 590 seeds: departure shifts plus frozen set B plus better car metrics are the only route to detectable claims |

TOP3: P,H,E
KILL: G,R1

**Where I disagree.**
- **Gating (G) vs the signal-ops reviewer**, who calls it the most promising new idea. The net says otherwise:
  - Only 8.2 of the 49.3 s/run of yield stops have *any* feeder signal within 300 m, and 0.2 s/run have every conflicting branch gated.
  - 247268795 (a third of all stopped time) has no signal within 2.5 km.
  - Gating makes sense in theory but has almost nowhere in this network to apply.
- **Routing (R1, examiner #1, Codex/Copilot penalties of 5-30 s).** Outside the two hotspots a minor approach costs 2.6 s against 2.0 s for a major pass. A per-link penalty therefore buys detours, not avoided stops. An examiner-style gap-acceptance cost from live major flow belongs in R2, not R1.
- **C at 15-25 s (Copilot) is too high.** The ambulance is queued, and a gap long enough for the whole queue is a red light without the signal head. That is E, done less honestly.
- **E over M.** If the column past the merge is dense, vacating a lane does nothing, while a red on the major road frees downstream capacity. Run M as a cheap sub-arm of E.
- **Evaluation.** Judge E, M and C per junction encounter (replay s6, s23, s29 and s33 with departure shifts), not by mean trip time. Bundle X, S and D into the P baseline run; they are hygiene, not options.
