# Bubble: spec

Implemented in `centar/bubble.py`, exactly as below. Nothing else is in the bubble.

## The user's words (verbatim, typos kept; [...] = cut)

> the buble looks at the 3 next semaphore controled intersections and for evry one of this looks at all the roads with intersecruons with semafores on them soo we search 3 deep intersections and 1 whide the idea of the buble is simple it looks at the trafic 3 infront and the closes dependencies left and right of the planed rute the ambulace shoud never get stuck on the semaphore the contol logic shoud priotise it passing true a small buble of nonstopic trafic it has apsulaute power(whit in reasin so 3 seconf yelol aplys) over all the semafores that we have looked in [...] soo when it need sto clasn the street it tur on all exiting lines and redd for enering in the intersecuon that way we dont blok the last green full also after pasing an intersection it shoud look at the nex thid semaphore so awahys looking at 3 before [...] in a case that the ambulance is more than 10 second on a light stuck and the light is green tha algoritam extends to 5 deep and 2 wide and so on until the ambulance passes

Answers to follow-up questions:
- 1 wide = next signal on each side road: follow every road out of the route junction (left, right, back) to the first signalised junction, skipping unsignalised junctions.
- Clearing = yes exactly: route junctions: the ambulance path and every movement leaving the route green, every movement feeding into the route ahead or crossing it red, 3 s yellow first. Side signals: movements heading toward the route junction red, movements going away green.
- Trigger = always: every signal runs the clearing rule from the moment it joins the bubble, queue or not, until the ambulance passes.
- Escalation = +2 deep +1 wide per 10 s: after 10 s stuck 5 deep 2 wide, each further 10 s still stuck 7/3, 9/4, ... no limit. Back to 3 deep 1 wide once it passes that light.

## Rules

1. **Window (deep).** The next D signalised junctions on the ambulance's remaining route (D = `--bubble-lookahead`, default 3).
   The route is read every step (`getRoute`, `getRouteIndex`), so live rerouting works. A junction is passed when the
   ambulance is on a normal edge after it; it leaves the window and the next one joins, so there are always D ahead
   (fewer near the destination).
2. **Rings (wide).** W = `--bubble-depth` (default 1). Ring 1: for every window junction, every street touching it that is
   not a route edge is walked (outgoing edges forward, incoming edges backward) to the first signalised junction. At an
   unsignalised junction the walk continues on the same street: the continuing edge with the smallest turn angle (same
   edge name preferred). It stops at a signal (which joins, parent = the junction walked from), a dead end, or after
   1000 m (implementation guard against endless walks, not a user rule). Ring k+1: the same walk from every ring-k
   junction, not back along the street to its parent and not onto route edges. A junction keeps the parent of the
   earliest window junction (closest to the ambulance).
3. **Target state**, set per link (`setRedYellowGreenState`).
   - Window junction: every link from the route approach edge is G, every other link r.
   - Ring junction: every link whose incoming edge comes from the parent's street is G, every other link r (including
     all links heading toward the parent). If the street toward the parent is one-way (no approach from the parent
     side): the signal keeps its normal program, but every link heading toward the parent is r in every phase.
4. **Always on.** A junction runs its target from the moment it joins until it leaves (window junction: ambulance
   passed; ring junction: its parent left or it is no longer reached). No queue checks, hold limits or lockouts.
5. **Yellow.** A link that goes from green to red shows `y` for 3 s first. On leaving, links that were green and are
   red in the normal program get 3 s yellow, then the normal program resumes. The phase to resume is the old rule
   (`recovery_phase`: the phase serving the most waiting cars, else the closest phase to what is showing).
6. **Escalation.** Stuck = drove < 5 m in the last 10 s and its link at the next route signal is green now. After 10 s
   stuck: D = 5, W = 2. Every further 10 s still stuck: D += 2, W += 1, no limit. After it passes that signal: back to
   the CLI values (3 / 1).

Events written to `signals.csv`: `join` (seconds = ring, 0 = route junction), `leave` (seconds held), `escalate`
(seconds = level, 0 = back to default).

## Open questions (where the spec was read literally or had to be interpreted)

- **Opposite carriageway.** It is a street touching the junction that is not a route edge, so it is walked as a side
  street: the next route junction is also reached in ring 1 from the opposite direction (when outside the window).
  Its target then equals the window target (approach from the parent side = the route edge).
- **A junction the route crosses twice** (Centar has a signal cluster crossed at route edge 1 and edge 16): it counts
  once, with its next visit as approach. After the first visit the approach switches to the second (no leave/join).
- **Signal clusters.** A signalised "junction" is a whole SUMO signal (cluster), not one crossing.
- **Ring junction reached by two streets.** The first walk (outgoing before incoming) wins; the street back to the
  parent is excluded for the next ring only on the last edge walked.
- **One-way fallback** forces red in every phase of a copy of the program (`<program>_bubble`); the 3 s yellow is
  applied first.
- **Stuck on green** uses the state of `getNextTLS` (first signal ahead, incl. the one being crossed).
- **Takeover moment.** Every plan junction is taken from the step it appears; the old "queue" scores and the max-hold
  rules are gone, so a window junction can be held as long as the ambulance needs.
- `predicted_seconds` (`--route-cost bubble`) still uses HEADWAY/STARTUP/MARGIN; it is a route-cost estimate and the
  bubble itself no longer uses them.
