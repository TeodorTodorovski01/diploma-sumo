# Council round 1: Claude-B (control-algorithm designer and red team)

Analysis only. Nothing under ~/diploma-sumo or the run folders was changed. Scratch scripts are in `claudeB_work/`
(holds.py, f2.py, gate.py, mlinks.py, net.py). New evidence comes from `out/b3/bubble3_LSRT/s*/signals.csv`, the
`kolona=` queue lines in `s*/log` (control.py:436 prints the leader chain ahead of a stopped ambulance every 10 s) and the SUMO teleport warnings.
Tags: **[M]** = I measured it in this round, **[C]** = read in the code, **[H]** = hypothesis.

## 0. Headline (read this if nothing else)
1. **Bug confirmed, and there are three related ones.** (a) Rings promoted to route escape R (exact lines below). (b) A ring signal that lies on the ambulance's *own* route shows **red on the route approach** while it is a ring. (c) A signal joined during an escalation step stays joined after the level drops back to 0. In s23, one escalation step plus (a) produced the three longest holds of all 20 runs: 346, 360 and 362 s. Route holds have no cap at all.
2. **Queue flush (B) is refuted for the cases that matter. [M]** Two runs hold 99% of the "spillback from a signal" bucket: s23 with 233 s and s30 with 167 s, out of about 404 s. In both, the signal ahead had been **green on the route for 2 to 5 minutes** and the queue still did not move. In s30 the ambulance is **first in line** (`kolona=0`), its next-signal link reads `'G'` for 150 s or more, and the jam only ends when SUMO teleports the blocker `p7163` (reason "jam") at t=2230. The s23 event (233 s) is **mislabelled**: the held signal's own approach edge `177629070#0` flows at rel speed 0.77; the jam sits upstream, on `413079608#1`/`173030587`. The queue head `p4279` (195 s wait, lane 445835813_2) has its next signal 1729 m away, so it is not even queued for the held signal. It is a blockage at intermediate unsignalised nodes. Both cases are gridlock, not a lead-time problem, and an earlier or longer green cannot fix them. Codex and Copilot rank B second on this bucket; that rests on the mislabel.
3. **Gating / perimeter control (user idea 2) has little to act on. [M]** Take the top-20 unsignalised stop junctions (1852 stop-s; ambulance approach edges excluded, checked twice). Only **312 s (17%)** have a feeder signal within 300 m on a non-ambulance approach. Drains exist for 930 s, but the two biggest drains were *already held green* (see point 2). The top hotspot, 247268795 (622 s, 34% of the total), has neither.
4. **New idea that fits the biggest hotspot: "merge courtesy". [M geometry]** At 247268795 the 1-lane minor road 465617657 merges (`m`) into **lane 0** of a 2-lane major road (1338976932: lane 0 goes to 465617661#0_0, lane 1 to _1). Moving major-road cars from lane 0 to lane 1 for about 20 s lets the minor queue zip in without stopping the major flow. This is the cheapest and most realistic lever on 32% of all LSRT stopped time, *if* the bottleneck is the merge gap and not dense flow further on (not yet settled, see M).
5. **Biggest artefact risk:** two of the biggest stops end in teleports. s23's gridlock window has 7 teleports between t=1922 and 1948. Any idea that "solves" these is solving SUMO gridlock. Report teleport-resolved events as their own row.

## 1. The suspected bug: verified, with lines

`bubble3.py` (R, the 35 s ring cap):
```python
80  def gate(self, plan, now):
83      for tls, info in plan.items():
84          if info["ring"] and tls in self.active and now - self.active[tls]["since"] >= RING_HOLD:
85              self.ring_blocked[tls] = now + RING_BLOCK
86      return {t: i for t, i in plan.items()
87              if not (i["ring"] and self.ring_blocked.get(t, -1.0) > now)}
```
`info["ring"]` is the ring the signal has in the *current* plan. `self.active[tls]["since"]` is set once, in `bubble.py:223` (`_join`), and a promotion never touches it. In `bubble2.py` step() (lines 60-63), a signal that becomes ring 0 is triggered, `_join` is skipped (`if tls not in self.active`), and the old hold just continues. From then on, lines 84 and 87 never look at it again. Route holds have no cap anywhere: there is no MAX_PRESENCE in the bubble path; `control.py:340` applies MAX_PRESENCE to the fixed preemption only.

**Data [M] (holds.py):** of 344 ring holds in 20 LSRT runs, exactly 2 were promoted (a trigger fired while the signal was held as a ring). Both are in s23:
- `GS_cluster_170638629…` joined as ring 1 at 1916, trigger at 1942 (26 s as a ring), released at 2276 = **360 s**.
- `GS_12432953582` joined as ring 1 at 1942, trigger at 1953 (11 s as a ring), released at 2304 = **362 s**.

**Related bug (b) [C+M]:** `plan()` builds the rings with `blocked = set(route)` (bubble.py:171), so a ring's `from` edge can never be a route edge. Yet `hit[0] in plan` (line 183) only excludes signals that are already in the plan. So a signal on the route *beyond the lookahead window* can become a ring of a window junction. `target()` (line 200) then turns everything red except `from`, which includes the ambulance's own approach. **[M] (f2.py):** 5 holds, 70 signal-s of red on the future route approach in 20 runs (s9, s19, s23×3). The time is small, but the controller is building a queue on its own path.

**Related bug (c) [C+M]:** at t=1909 in s23 the only escalation step of all 20 runs fires. `bubble2.py:63` `if self.level or eta <= self.need(cars)` joins every window signal, including `joinedS_1839677183…` at **ETA 68 s**. The level resets at 1913, but `self.joined` keeps the signal, which is then held **346 s** while the ambulance waits in the jam.

**Pattern (d) [M]:** R caps each ring hold but not the duty cycle. While the ambulance is stuck in s23 (1942-2304), six ring signals cycle 35 s red, 35 s free, 35 s red, and so on, for 6 minutes. A passed route signal (`GS_cluster_170727995`) even comes back as a ring and cycles. Across the runs, 13 ring signals were joined 3 or more times in one run (56 joins).

## 2. Question 1: route the ambulance through signals?
**Short answer: as a static preference it is an expected-value wash (|effect| < 10 s, which 20 seeds cannot detect). A live penalty that applies only when a queue is observed is worth one arm.**
- [M] (mlinks.py) An LSRT static route crosses on average **14.2 minor-yield (`m`) links, 9.9 signals and 91.9 other junctions**. The yield-queue stops total 49 s/run, which is about **3.5 s per `m` crossing**. That is a heavy tail: 63% of it is one junction in 2 seeds.
- A detour costs about 65 s/km at 15.9 m/s. Avoiding one `m` link only pays if the detour is shorter than about 55-100 m. Each extra signal costs the ambulance about 1.1 s (11 s / 9.9 signals) plus about **90 signal-s of holds** (885 / 9.9, rings included) of disruption to cars.
- Precedent: time-based live replanning already took yield stops from 49 to 8 s/run, yet trips got 63 s longer (the routes were +1.6 km).
- **Penalty:** a static 5-10 s per `m` link, which equals the expected delay. A live penalty of +30 s on an `m` link only while its minor approach has 3 or more halting cars or its exit edge mean speed is below 2 m/s, with hysteresis and replanning at most every 30 s. Never penalise unsignalised `M` links: they are 92 per route and cannot be avoided.
- **Honest test:** (1) compute the static routes offline (sumolib Dijkstra, weights = free time + penalty) for penalties 0/5/15/30 on the 20 seeds. Report Δkm, Δm-links and Δsignals before any simulation. Pre-register: drop a penalty if it adds more than 500 m mean. (2) Run LSRT with the routes for 0 and 15 s, plus the live-conditional arm. Paired trip time is the metric; pass = mean ≤ -10 s with a CI that excludes 0, signal-seconds held up by no more than 10%. Expect a fail at n=20. Say this upfront.

## 3. Ideas as bubble4 letters (code-level)
Seconds = s/run of LSRT ambulance time. "Ceiling" = the bucket it targets. Hooks refer to the current files.

### P: Promotion-safe cap plus a stall-aware route-hold release (fix bugs a-d)
- **Hook:** `_join` (store the origin), `gate()`, `plan()`, `escalate()`.
```python
def _join(self, tls, ring, now):            # bubble3 override
    super()._join(tls, ring, now); self.active[tls]["origin"] = ring
# (a) promotion = a fresh route hold: in step(), when a ring-origin tls triggers as ring 0
a = self.active[tls]
if a["origin"] and info["ring"] == 0: a["since"], a["origin"] = now, 0   # do NOT put it in ring_blocked
# (b) plan(): never make a route signal a ring
route_tls = {self.tls_of_edge.get(e) for e in route[index:]}
if hit[0] in route_tls: continue
# (c) escalate(): on reset to level 0, un-join joins made only because level > 0 whose eta > need
# (d) route hold release while stalled; is_stuck() already calls stall.update() -> cache it, don't call twice
if info["ring"] == 0 and self.stalled and now - a["since"] > ROUTE_HOLD (60) and dist_to(tls) > 30:
    drop tls; self.joined.discard(tls); self.route_cool[tls] = True
# no re-trigger while self.stalled and route_cool[tls]: need() grows with halting cars (triggers seen
# at ETA 58-77 s), so a plain re-trigger would rejoin on the next step and flap.
# clear route_cool once the ambulance has driven >= 20 m
```
- **Evidence:** section 1; 11 route holds ≥ 60 s (about 1540 signal-s), plus 722 ring-origin signal-s, in 20 runs.
- **At stake:** about 0 s for the ambulance (honest). Cars: about 50-100 signal-s/run less red in 6 seeds.
- **Credibility:** high (a correctness fix). Run it first and use it as the new baseline for every other letter.
- **Red team:** releasing a route signal while the ambulance is 200 m back means it must re-trigger. If the ETA is wrong, a line stop can appear. Count line stops (today 1/168).
- **Test:** LSRT vs LSRT+P, 20 seeds. Pass: zero holds > 60 s, zero promoted-ring escapes, no red on a future route approach, line stops ≤ 2 in 20 runs, ambulance time not worse (mean CI upper bound ≤ +30 s), signal-seconds held down.

### D (new): Deadlock detector, honest gridlock flag, stop feeding the jam
- **Hook:** a new `diagnose(now)` called at the top of `Bubble3.step()`.
```python
if stalled_for >= 30 and next_tls_link_state(amb) in "Gg" and green_for(next_tls) > queue_seconds(halting_between)+10:
    head, chain = leader_chain(AMB)                 # what control.py already prints
    self.events.append((now, head, "bubble", "deadlock", wait(head)))
    freeze rings: no re-join of ring junctions within 300 m (stop the 35/35 cycling)
    keep route signals green, but no new joins downstream of the blockage
```
- **Evidence:** s23 and s30: green for minutes, queue not moving, ended by teleport (s30) or with 7 teleports nearby (s23). In s33 a ring hold 15 m downstream (`cluster_12540075726`, 1924-1950) came before the 172 s teleport-resolved stop at 170703030 [H: the ring built the gridlock].
- **At stake:** ambulance about 0-10 s (it mostly cannot unlock real gridlock). Cars: about 1000 signal-s in s23 alone.
- **Credibility:** high. Its main value is the **thesis metric**: label these events and report "stopped time excluding teleport-resolved gridlock".
- **Red team:** none on time. The risk is the reverse: authors may drop "artefact" events selectively. Pre-register the rule (event ends within 15 s of a teleport within 300 m).
- **Test:** re-label the existing 20 LSRT runs offline with the rule (no new sims), then LSRT+P vs LSRT+P+D. Pass: ring cycling during a stall goes to 0, ring signal-s drops, ambulance time not worse.

### M (new): Merge courtesy: vacate the target lane of a major road at an `m` merge
- **Hook:** `assist_unsignalised(now)` in step(). Precompute from the net, for each route transition (e_in, e_out) through a non-TLS node with state `m`, the major approaches whose lane k feeds the same out-lane.
```python
for v in vehicles on major lane k within 150 m (or <=10 s) upstream of node, while ambulance ETA to node <= 30 s:
    if equipped(v) and lane k+1 exists and connects onward:      # compliance knob
        traci.vehicle.changeLane(v, k+1, T)                      # normal LC safety (default mode)
```
- **Evidence [M]:** 247268795 = 622 s (s6, s23) = 63% of the yield bucket and 32% of all LSRT stopped time. Its geometry matches exactly: the minor road and major lane 0 both feed 465617661#0_0, and major lane 1 feeds _1. **H1 is NOT settled.** In the 238 s s23 event, 4 of about 25 `kolona` samples (t=1290, 1310, 1330, 1490) show a short chain of 8-13 cars ending in free flow on 465617661#0. The rest hit the 50-car cap, with heads at signals further on (22949449, 670094072#0). So the column past the merge is often dense. M only helps if the merge gap is the bottleneck. The per-second leader log in the diagnostic re-run (section 5) settles this before M is built.
- **Activation length:** scale it with the queue, as G does: `T = 2.0 + 2.5*k` (k = 12 gives about 32 s, not 20 s).
- **At stake:** ceiling about 31 s/run (622/20). Realistically 10-20 s/run, all of it in 2 seeds. Other `m` merges with a free parallel lane need checking (gate.py can list them).
- **Car cost:** very low. Major traffic changes lane and does not stop.
- **Credibility:** medium-high. This is ordinary courtesy at a merge, and C-ITS EVA could deliver it.
- **Red team:** `changeLane` with the default mode respects safety, so it cannot force a car in. Check that no lane-change mode bits are disabled. If lane 1 is saturated it silently fails: log the success rate. It is lumpy (2 seeds), so report it per junction, not as a mean.
- **Test:** LSRT+P vs LSRT+P+M, 20 seeds, plus s6/s23 replayed. Metric: ambulance delay at junctions where M fired, and major-lane-1 delay. Pass: ≥ 50% cut in stop-s at activations, major-road delay ≤ 5 s per activated vehicle, no rise in collisions or teleports.

### G: Gap creation on 1-lane major roads (C), via openGap
- **Hook:** same `assist_unsignalised`, used when no parallel lane exists.
```python
need = 2.0 + 2.5 * k   # k = cars ahead of AMB in the minor queue (leader chain), seconds of major-road gap
v = first major vehicle with time-to-node in [need, need+6] s
traci.vehicle.openGap(v, newTimeHeadway=need, newSpaceHeadway=need*v_speed, duration=need+5, changeRate=0.5, maxDecel=2.5)
```
- **Evidence:** yield bucket 49 s/run. The ambulance is in a queue in 87% of long-stop seconds, so the gap must cover k cars. At 247268795, k = 12 needs about 32 s, which is a virtual red on the major road. **Only use it when k ≤ 4 (gap ≤ 12 s).**
- **At stake:** ceiling 49 s, realistically 5-10 s/run once 247268795 is left to M.
- **Car cost:** medium. Every activation slows a platoon on the major road.
- **Credibility:** medium (imposed cooperative control). Say it is a connected-vehicle assumption.
- **Red team:** openGap with maxDecel 2.5 is very smooth, and real drivers would brake later and harder. Require `--collision.action warn` counts = 0 extra, and report the number of activations × major-road vehicle delay.
- **Test:** LSRT+P+M vs +G, 20 seeds. Metric: delay at activated yield junctions. Pass: ≥ 50% cut there, major-road delay ≤ 5 s/run total, no extra collisions.

### V: Connected-car EVA warning (required idea)
- **Hook:** new `v2x(now)` in step(). Assign equipment once per vehicle: `equipped = zlib.crc32(f"{veh}:{seed}:eq".encode()) % 100 < PEN`. This way the same cars are equipped in every arm (common random numbers). Python's `hash()` is salted per process and would break this. Compliance is a separate per-vehicle hash, and reaction delay is 1-3 s (sensitivity run at 5 s).
```python
# equipped/compliant: zlib.crc32(f"{veh}:{seed}:eq".encode()) % 100 < PEN  (NOT hash(): salted per process)
targets = vehicles on remaining route edges with route-distance to AMB in [25, D_warn]   # D_warn 200/350/500 m
        + vehicles on approaches of the next unsignalised nodes the AMB reaches in <= 30 s
for v in targets after delay:
    if on AMB route edge, multi-lane:  changeLane(v, lane != AMB best lane, 15)
    elif on AMB route edge, 1 lane:    changeSublane(v, -min(0.8, lane_w - v_w)/2)     # negative = right (traci doc)
    elif conflicting approach of a node AMB passes in < 10 s and stop is comfortable (d > v^2/6):
        slowDown(v, 0, d/v)   # keep the box clear; never force a stop it cannot make
    restore: setSpeed(v, -1) after AMB passed
```
- **Sweeps:** penetration 0/25/50/100% × compliance 50/100% (6 arms, not 25). Warn distance 350 m fixed, with one 200/500 m sensitivity run at 100/100.
- **Evidence:** mid-edge moving loss 62 s/run (77% on 1-lane edges, where only the sublane pull-right of about 0.4 m works). Queue stops: 87% behind cars, but in the two big spillback events the cars had nowhere to go. "Keep box clear" goes after the gridlock seed: the s33 and s23 teleports were on *internal* junction lanes.
- **At stake:** ceiling about 60-80 s/run (mid-edge plus the yield parts), realistically 5-20 s/run at 100/100 and near 0 at 25%.
- **Car cost:** low to medium (hold-backs).
- **Credibility:** medium. EVA warnings are real (ETSI DENM, NordicWay). The response model is assumed.
- **Red team:** TraCI makes compliance instant and perfect. `changeSublane` on a 1-lane road can make room that real kerbs and parked cars would not give. Hold-backs at 100% compliance turn into a virtual red on every junction, i.e. a hidden gating controller. V also overlaps with the bluelight device (25 m): an equipped car inside 25 m gets both, so report the V gain only for targets beyond 25 m.

### W: The user's "signal broadcasts move-aside" idea
- **Hook:** in `_join` when `ring == 0`, mark `self.broadcast[tls] = now`. Each step apply V's response to vehicles on that signal's approach lanes (`tls_links` in_lanes) **and on the first 100 m of its exit lanes**. Penetration is 100% (everyone sees the signal); compliance is the knob (25/50/75%).
- **Evidence:** it only acts near taken-over signals. Signal-approach loss left is **11 s/run** (4 s excess). The spillback cases near signals are gridlock beyond the signal (section 0, point 2), where moving aside adds no capacity.
- **At stake:** ceiling about 11-15 s/run, realistically ≤ 5 s.
- **Credibility:** low to medium. The warning exists in the real world; a "green + flashing yellow = move aside" meaning does not. Present W as V with roadside units, not as a new signal aspect.
- **Red team:** same as V. It also relabels the bluelight effect as a "signal" effect. Run W with and without bluelight.
- **Test:** LSRT+P vs +W at compliance 25/50/75%, 20 seeds. Metric: signal-approach loss and stops within 150 m of held signals. Pass: ≥ 5 s/run less signal-approach plus queue loss, no extra collisions. Expect a fail. A fail is still a useful result for the user idea.

### X: Gating / perimeter control round an unsignalised bottleneck (required idea 2)
- **Hook:** extend `plan()` with "gate" entries; `target()` handles them; R-style cap in `gate()`.
```python
for node on route ahead within 600 m, not a TLS, flagged blocked (AMB link 'm' and halting>=3 on AMB approach,
                                                 or exit edge occupancy > 0.4 and mean speed < 2 m/s):
    feeders = [self._walk(e, False, blocked) for e in node.getIncoming() if e not on route]      # signal upstream
    drains  = [self._walk(e, True,  blocked) for e in node.getOutgoing()]                        # signal downstream
    feeder: info = {"ring": 1, "gate": "feed", "from": None, "toward": edge_toward_node}   # target(): forced red toward node
    drain:  info = {"ring": 1, "gate": "drain", "from": exit_edge}                         # target(): green from exit
join when ETA_amb(node) <= t_travel(feeder->node) + 2.5*k_queue + MARGIN   (300 m feeder = 22 s + queue)
cap 35 s, origin-aware (letter P), freeze if D fires
```
- **Evidence [M] (gate.py), top-20 static LSRT stop junctions (1852 s):** a feeder within 300 m on a non-ambulance approach exists for **312 s (17%)**: cluster_1839677224 (176 s), 6275293489 (66), 4520378501 (31), 480882513 (22), 3818709844 (17). Drains exist for 930 s, but the two largest (1831025655 → joinedS at 190 m, 1848443671 → cluster_1848443686 at 67 m) were already held route-green by bubble and did not drain. The top hotspot 247268795 has no signal within 300 m on any arm. On its major approach, the walk finds none within 1500 m.
- **At stake:** ceiling about 16 s/run (312/20), realistically ≤ 5 s.
- **Lead time:** a feeder at 300 m stops inflow at the node only about 22 s after it turns red, so the gate must act about 30-50 s before the ambulance arrives. That is longer than R allows.
- **Car cost:** high per activation. Feeders sit on major roads, and holds over 35 s go with +13.7 halting cars per signal.
- **Credibility:** medium as a concept (perimeter metering is real), low as a fit for this data.
- **Red team:** this is the ring mechanism moved to new places, and the ring mechanism is the main suspect for the s33 gridlock. A red feeder does not empty the 300 m already in front of it. A drain green into a gridlocked exit does nothing (s30). Most of all, it raises the chance of the teleport-resolved stops that "end" a jam for free.
- **Test (only if D shows non-gridlock blocks next to feeders):** LSRT+P+D vs +X, 20 seeds. Metric: stop-s at gated junctions, gated-feeder halting cars, teleports. Pass: ≥ 50% cut at gated junctions, feeder holds ≤ 35 s, teleports not up.

### L2 (new): Queue-aware lane choice for the ambulance
- **Hook:** `ambulance_lane(now)` in step().
```python
if speed(AMB) < 2 and lane count > 1:
    for each adjacent lane that still connects to the next route edge:
        if halting_ahead(lane) + 1 < halting_ahead(current) and gap ok: traci.vehicle.changeLane(AMB, lane, 5)
```
- **Evidence:** 49% of long-stop seconds are on 2-4 lane edges. In s23 the ambulance stood 195 s behind `p4279` in lane 445835813_2, although lanes 0 and 1 also lead straight into 413079608#1. This one fails there too, because the exit was jammed. Ceiling is part of the 25 s/run mid-edge queue, realistically 3-8 s.
- **Car cost:** none.
- **Credibility:** high (drivers do this). Alternatively set `lcAssertive`/`lcSpeedGain` on the `amb` vType.
- **Red team:** SUMO lane changes in a standing queue can squeeze through gaps no real van uses (the sublane model is at 0.8 m). Check the minimum lateral gap.
- **Test:** LSRT+P vs +L2, 20 seeds. Metric: stop-s on multi-lane edges. Pass: down ≥ 30%, no extra collisions.

## 4. Ranking (my vote input)
| letter | realistic s/run | car risk | credibility | test first? |
|---|---|---|---|---|
| P fix | 0 | reduces | high | yes, the new baseline |
| D detector + flag | 0-10 | reduces | high | yes (with P) |
| M merge courtesy | 10-20 (2 seeds) | very low | med-high | yes |
| V EVA warning | 5-20 at 100/100, ~0 at 25% | low-med | medium | yes, as a sensitivity study |
| L2 lane choice | 3-8 | none | high | cheap add-on |
| G openGap (k ≤ 4) | 5-10 | medium | medium | after M |
| Q1 live m-penalty | ±10 | none | high | one arm |
| W signal broadcast | ≤ 5 | low | low-med | fold into V |
| X gating | ≤ 5 | high | low (for this data) | no, unless D shows non-gridlock blocks |
| B queue flush | ~0 (refuted for s23/s30) | medium | medium | no |

## 5. Test protocol for all letters
- **Baseline** = LSRT+P. Each new letter is added alone, using the same 20 seeds and the same equipped-vehicle hashes.
- **Primary metric:** paired trip time. **Secondary:** stopped time *excluding teleport-resolved events*, line stops, signal-seconds held, extra halting cars, collisions (warn count), teleports in window.
- **Pass:** mean gain ≥ 10 s with a CI that excludes 0, OR (for M, G, L2) ≥ 50% cut in stopped time at the targeted junctions, counted on activations. Plus: collisions not up, teleports not up, holds not up by more than 10%.
- **Before any arm:** one diagnostic re-run of s23 and s30 logging, per second: the first 5 leaders (id, lane, speed, waiting reason), the signal phase of the held route signal, and the teleport ids. This settles whether the big events are real gridlock or a lane-change deadlock artefact.
- **Variance:** do not claim a mean effect below about 30 s with 20 seeds (sd 87 s). For M, G and L2, judge on per-activation junction delay, not trip time.
