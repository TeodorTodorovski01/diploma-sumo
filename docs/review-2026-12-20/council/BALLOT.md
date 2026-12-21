# Council round 2: BALLOT (vote on all ideas)

All round-1 answers are in this folder: r1_claudeA.md, r1_claudeB.md, r1_codex.md, r1_copilot.md, r1b_codex.md, r1b_copilot.md.
Three outside traffic-engineer reviews: ../panel/review_signal_ops.md, review_its_future.md, review_examiner.md. Read them; they change the picture.
Key cross-cutting facts that emerged (check them in the files):
- Bug confirmed in code (r1_claudeB): ring->route promotion escapes R cap; route holds uncapped; escalation-joined signals stay held; route signal can become ring.
- Gating (G): only ~8 s/run of yield stops have any signal within 300 m upstream; 0.2 s/run fully covered; hotspot 247268795 has no signal within 2.5 km (r1_claudeA). Ceiling ~10-16 s, realistic 2.5-5 s.
- Queue flush (B): 99% of the spillback bucket is s23+s30; s30 ended only by teleport, s23 mislabelled (r1_claudeB). Weakened.
- Two hotspot junctions hold ~782 of 812 s stopped at minor approaches; 247268795 alone ~1/3 of all stopped time (only ~2 seeds).
- Signal-preferring routing: static net ~ +7 s at P=10 (CI -1..+16), ~0 at P=20, negative beyond (r1_claudeA).
- Examiner: bubble3_LSRT has a small but significant car cost by better metrics (-19.6 arrived cars, CI -33..-7; speed -0.018 m/s), p500 none. Power: 10 s at 80% needs ~590 seeds.
- Signal-ops: regular baseline ambulance never passes red (no jmDriveAfterRedTime) -> savings inflated; takeovers have no all-red/min-green/ped clearance; no hold timeout.
- ITS: V2X penetration in North Macedonia ~0% now, low single digits by 2035 for built-in; phone-app channel 10-30% plausible; gain scales ~ (pen x compl)^2 on single-lane queues.

## Ideas (ID: name: one-line mechanism)
P:  Hold-safety fix: fix the 4 bugs, cap every hold (ring 35 s, route/escalation hard release ~60-90 s, cooldown), stale-feed release.
S:  Deployable takeover sequence: min green + ped clearance + yellow + all-red on every takeover, applied to all preempting arms.
B:  Queue flush with downstream-space check (lead = startup + n*headway; hold exit's feeders red / interlock; no flush into blocked link).
C:  Gap creation at yield junctions: TraCI openGap/slowDown on major-road cars when ambulance queued on minor approach (bounded, <=4 cars ahead).
M:  Merge courtesy: at hotspot merges move major-road cars to the far lane (changeLane) so minor queue can merge.
E:  Emergency-only (dark standby) signal at recurring unsignalised hotspots: normally off (O/o link states), switched on for the ambulance.
G:  Gating / perimeter control: upstream feeder signals red + downstream exit green around an unsignalised bottleneck.
R1: Signal-preferring static routing: penalty P per unsignalised minor approach.
R2: Hysteretic / predicted-stop live rerouting with a detour budget (replan only when a stop is predicted; avoid known hotspots, <=1 km).
V:  Connected-car V2X warning: equipped cars (pen 0/25/50/100 x compl 50/100, reaction 2-5 s) move aside / pull over / hold back from the ambulance's next junction.
W:  Signal "move-aside" broadcast at taken-over signals (fold into V as roadside units; no new signal-colour meaning).
L2: Ambulance picks the lane with the shorter queue.
T:  T takeover-floor sweep (12/16/20 s) + shorter ring holds (~20 s) to cut early holds (885 signal-s/run).
D:  Deadlock detector + flag teleport-resolved events (honesty metric, ~0 s gain).
X:  Baseline fix: regular arm with ambulance allowed through red after a short wait (jmDriveAfterRedTime), as the honest "no priority" reference.
K:  Ambulance speed 65 km/h as a sensitivity case for ALL arms (not a controller win).
H:  Method: departure-time shift (0-135 s in 15 s steps per seed) to get ~200 paired runs; equivalence bounds; better car metrics (arrived, total delay, cross-street delay, p95 wait); demand 1.5/1.9/2.2; frozen set B.

## How to vote (strict format, so it can be tallied)
1. A table with EVERY idea: | ID | gain 0-10 | credibility 0-10 | car-safety 0-10 | one-line reason |
   gain = expected ambulance seconds saved (or, for P/S/X/D/H, value to the thesis); credibility = defensible & realistic; car-safety = low harm to other traffic.
2. A line exactly:  TOP3: <ID>,<ID>,<ID>   (in order, best first; what should be built/run FIRST for generation 4)
3. A line exactly:  KILL: <ID>,<ID>   (ideas that should be dropped)
4. Max 250 words of argument: where you disagree with the other members and why. Be blunt.
