# Plan

**Goal.** Diploma thesis: does live route replanning and signal preemption cut
ambulance travel time in Skopje, and at what cost to other traffic and safety?

**State (2026-12-08).** Simulator, CLI, census demand, heat maps and SPSA training
work. A review with test runs found no significant gain yet and unfair baselines.
Details: [REVIEW-2026-12-08.md](REVIEW-2026-12-08.md).

Design for the central controller: [DESIGN-central-controller.md](DESIGN-central-controller.md).

**Next steps.**
1. ~~Fair baselines~~ done 2026-12-08: fastest route, original signals by default
   (`--force-cycle` opt-in), `--ambulance-model plain|bluelight`, `--sumo-route`,
   collision warn, unfinished trips written.
2. Fix preemption: yellow/all-red, active program, max hold, ETA trigger.
3. Rescue lane arm (sublane model).
4. Census demand with warm-up; teleports under 1%.
5. Paired experiments: many trips × seeds × demand levels, with CIs.
6. Drop or redo SPSA training.
7. Validate against TDPS counts and measured travel times.

8. 2026-12-09: Centar + Karpoš map (185 signals, census cut from the city). Batch
   running: 17 arms (stuck, regular, fixed 120–260 m, bubble depth 0–3 and look-ahead
   1–6, bubble_plain, bubble_sumo) × scales 0.5/0.75/1 × 20 seeds, in `~/diploma-sumo-runs/`.
   CSV export: `docs/review-2026-12-08/collect.py`.

**Open risks.**
- No real signal plans (UTOPIA data is on request only).
- Hourly demand profile is a proxy.
- Skopje Lite census runs take about 10 min each; Centar + Karpoš about 4 min.
- Census at 8 am is heavy on Centar + Karpoš: 2–3% of cars teleport at 0.75–1×.

## Experiment design (decided 2026-12-18)
Siren (bluelight: passes red, cars form a rescue lane) is the baseline in every arm. Arms in docs/review-2026-12-08/job.sh.
- **Main test** (same SUMO route, only signal control differs):
  - `regular`: siren only, no access to the signal network.
  - `preempt` / `pNNN`: + fixed preemption of the next signal at N m; sweep p050 p100 p150 p200 p300 p500 for the best distance.
  - `bubble`: + dynamic bubble: next 3 signals on the route (signals only) + 1 ring of connected signals. Trigger unchanged
    (act when the queue ahead takes longer to clear than the ambulance needs to arrive, or within 120 m).
- `legacy_bubble`: prior-art route preemption (`--controller legacy`, [LEGACY-BUBBLE-SPEC.md](LEGACY-BUBBLE-SPEC.md)): every route signal called by ETA vs queue clearance (min 30 s), no rings. The user's bubble is compared against it.
- **Second test** (live route replanning every 30 s): `regular_live`, `preempt_live` / `pNNN_live`, `bubble_live`, `bubble_rr`.
- Dropped from the thesis: `stuck`, `*_plain`, `lNdM` sweep (kept in job.sh as legacy names). Old result folders named `bubble` are now `bubble_live`.
- Open: bubble activation timing (only-when-needed vs all 3 at once vs time window); research on real systems and papers pending.
- Bubble rewritten 2026-12-19 to the literal spec in [BUBBLE-SPEC.md](BUBBLE-SPEC.md) (old latch/queue/blocker rules
  removed). All old `bubble*` / `lNdM` data is from the old rules: redo. `regular` / `pNNN` data stays valid.
- Blocker for rush hour (2.2x): SUMO 1.28 segfaults with --car-rerouting in ~30% of runs.
- **bubble3a** (2026-12-20): bubble2a's net rebased onto the bubble3 LSRTEQ shell ([BUBBLE3A-DESIGN.md](BUBBLE3A-DESIGN.md)).
  Arms `bubble3a`, `bubble3a_live`; weights `centar/bubble3a_weights.npz` (not committed) after `bubble3a_train.py --export`.
  The old `bubble2a` controller stays on branch `bubble2a` only.
