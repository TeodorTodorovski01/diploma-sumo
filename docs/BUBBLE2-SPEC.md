# Bubble2: spec

Implemented in `centar/bubble2.py` (subclass of `DynamicBubble`). Everything in `docs/BUBBLE-SPEC.md` holds
(window, rings, target states, 3 s yellow, release, escalation) except **when a signal takes over**.

## The user's words (verbatim, typos kept)

> this is a top level arhitecture desing demand the semapfhore shoud turn on at the lates posible time +some safety margin in order to let trye the ambulance soo turing on the last signal bedor the one in hte mifle if the situation requers is aceible no longer distances are okay soo desing bubble2 with this in mind

Why: on the new Skopje map the always-on bubble held 26 signals for 12 901 s in total (side streets red for minutes
while the ambulance was km away), 195 teleports vs ~35 for other arms, +39% car waiting, for ~14 s ambulance gain.

## Rules

1. **Route junction J joins when `eta(J) <= need(J)`.**
   - `eta(J)`: the ambulance's fastest possible arrival at J's stop line: remaining length of the current edge plus the
     route edges up to J, each divided by the ambulance's max allowed speed there (edge speed limit x speedFactor,
     capped by the vType maxSpeed). Fastest arrival = latest safe moment. A stopped ambulance still has a finite ETA.
   - `need(J) = YELLOW (3 s) + STARTUP + HEADWAY x n + MARGIN (5 s)`; n = cars between the ambulance and J's stop line:
     the halting count of the longest lane of every route edge from the ambulance's edge up to J's approach, summed.
     A longer queue raises `need`, so the junction joins earlier: the only reason to take over early.
2. **Stays until passed.** A joined route junction is kept until the ambulance passes it (no flapping back when the
   ETA grows); this is for stability.
3. **Ring junction** joins when its route junction (its root parent) joins and leaves when it leaves (the latest
   moment its gating matters).
4. **Escalation** (stuck, level >= 1): every signal of the enlarged window and rings joins at once.
5. **Events:** `join`, `leave`, `escalate` as in bubble, plus `trigger` (seconds = eta when the route junction joined)
   to check the margin.

CLI: `--controller bubble2` (uses `--bubble-lookahead`, `--bubble-depth`).
