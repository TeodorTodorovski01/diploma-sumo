# Legacy bubble (`--controller legacy`, arm `legacy_bubble`)

The best route-level signal controller that published research and real deployments support. It is
the prior-art arm the user's own bubble ([BUBBLE-SPEC.md](BUBBLE-SPEC.md)) is compared against.
Code: `centar/legacy_bubble.py` (`LegacyBubble`, same interface as `DynamicBubble`, reuses its yellow,
takeover and hand-back code). Nothing here is tuned toward a result.

| # | Rule | Source |
|---|------|--------|
| 1 | Route-based, multi-signal: every signal ahead on the remaining route is considered, not only the next one. | Kamalanathsharma & Hancock 2010 (whole-route plan, -13% EV time vs per-intersection); Finland / Queensland sequential greens (docs/research/papers.md, real-world.md) |
| 2 | Per-signal trigger: `eta <= max(lead, MIN_PREEMPT_S)`. `eta` = free-flow seconds (sum of remaining edge length / speed limit) from the ambulance to the stop line, so a stopped ambulance keeps a finite ETA. `lead` = `STARTUP + HEADWAY x halting + MARGIN` on the longest approach lane that leads to the ambulance's next route edge (only that approach, not the route; bubble-review.md finding 9). `MIN_PREEMPT_S = 30 s`. | Opticom GPS ETA trigger, US 6,243,026 (example "Minimum Preempt 30 s / 820 ft", real-world.md); Queensland "green before arrival so queues clear"; Kamalanathsharma & Hancock offsets from measured queues |
| 3 | Preemption phase, no invented state: the program phase that gives the ambulance's link green and serves the most waiting cars on other links (`best_phase`). Conflicting approaches are red because that phase says so. 3 s yellow before every switch (`YELLOW`, `yellow_state`). Chosen once at the call. | Standard preemption (side streets held red), real-world.md |
| 4 | Hold until the ambulance has passed the approach edge. Safety: `MAX_PRESENCE = 120 s` per signal, then release and lockout (no new call at that signal until the ambulance has passed it). No Stall request-drop: Opticom's "standing queue extension" keeps the preempt while traffic is queued, and the ambulance's own stall is exactly when the queue matters. | Opticom hold / standing queue extension (US 6,243,026); Max Presence timer, real-world.md section 7 (value is a thesis choice, not from a source: UNVERIFIED) |
| 5 | Exit: 3 s yellow, then the normal program at the phase serving the most waiting cars (`recovery_phase`). | Real controllers' exit-phase option; TRB 2007 exit transitions, real-world.md section 7 |
| 6 | No neighbour rings and no side-signal control. | Not in published research (patents only) |

No rule had to be changed; the notes support all six.

Details and shortcuts
- A signal over several junction nodes: all consecutive route approaches into it count as one call (links merged).
- A signal the route crosses twice: held per visit; the second visit is a new call.
- `called()` skips the queue lookup when even a full approach lane (length / 7.5 m) would be cleared by then.
- The ambulance's own halting car on its lane is counted in the queue (over-count of one car, 2 s).
- Events in `signals.csv`, controller `legacy`: `start` (seconds = ETA at the call), `release` and `release_max` (seconds held).
- Final print is the same as the bubble's: `bubble: N signals used, X s held in total`.
