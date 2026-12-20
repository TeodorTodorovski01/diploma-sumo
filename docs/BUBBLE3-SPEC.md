# Bubble3: spec

`centar/bubble3.py`, subclass of `Bubble2` (`docs/BUBBLE2-SPEC.md`). `--controller bubble3 --bubble3-fixes <letters>`;
letters are any subset of `LSRTEQ`, each switchable alone; no letters = bubble2. Other controllers are untouched
(bubble2 only gained two no-op hooks, `is_stuck` and `gate`). Constants are at the top of `bubble3.py`.
Why: `analysis/ns20/why_jams` and `why_bubble2` (escalation gridlock, ring junctions held red for minutes,
take-over lead 16 s vs legacy 32 s, ETA ignoring queues, queue counted on one lane).

- **L** escalation level capped at 2 (window +4, depth +2). While capped and still stuck, nothing changes; the level
  still resets when the next signal changes.
- **S** "stuck" (escalation trigger) additionally needs: the bubble2 test (stalled < 5 m in 10 s and next signal green),
  AND speed < 0.5 m/s, AND next route signal (`getNextTLS`) < 25 m away, AND no leader within 15 m
  (`getLeader`, so a queue or a car in the junction box counts as a leader). Judgement: green is kept as required
  because a red at the stop line is the take-over's job, not escalation's. After the level returns to 0, no new
  escalation for 60 s.
- **R** a ring junction (ring >= 1) is held at most 35 s from its join; then it is dropped from the plan (normal
  `_leave`: yellow, then program) and cannot be re-taken for 35 s. Route junctions (ring 0) unaffected.
- **T** `need = max(need, 20 s)`.
- **E** if the ambulance speed < 5 m/s: `eta = max(free-flow eta, min(distance / max(speed, 1 m/s), 60 s))`.
  Note: this makes ETA larger, so a slow ambulance joins later, not earlier.
- **Q** halting cars summed over all lanes of every route edge up to the signal (bubble2: longest lane only).
