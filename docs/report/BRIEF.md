# Brief: explainer PDF of the diploma-sumo work

## Goal
Write a LaTeX document and compile it to `docs/report/explainer.pdf`. Reader: the thesis author, who wants to
UNDERSTAND what was built, how it works and what the results say. No word limit; clarity is the target.
Plain, simple English, short sentences. Explain every term the first time (SUMO, TraCI, preemption, phase,
rescue lane, seed, teleport...). Use figures, tables and small diagrams (TikZ is fine) wherever they help.

## Rules
- Every number must come from a file listed below. Never invent numbers, papers or results. If something is
  unknown, write "not measured yet".
- Write everything under `docs/report/` only (tex, figures, scripts). Do not edit any other file in the repo.
- Figures: matplotlib scripts in `docs/report/fig/` run with `venv/bin/python` (matplotlib 3.11 is installed).
  Read CSVs/XML read-only; do not run simulations.
- Compile with `pdflatex` (or `xelatex`), run twice for references. The final PDF must build without errors.
- Leave two clearly marked sections with "Pending: filled in later" for: (a) Code review findings,
  (b) SUMO crash investigation. Another process will fill them.

## Sources (read these)
- `README.md`, `wiki/*.md`: what the project is, CLI options.
- `docs/PLAN.md` (esp. "Experiment design (decided 2026-12-18)"), `docs/TESTING.md`,
  `docs/REVIEW-2026-12-08.md`, `docs/DESIGN-central-controller.md`.
- Code: `centar/scenario.py` (builds a scenario, demand, ambulance route), `centar/control.py` (runs SUMO via
  TraCI: replanning, fixed preemption `preempt()`), `centar/bubble.py` (dynamic bubble controller),
  `centar/demand.py` (census-based Skopje demand), `docs/review-2026-12-08/job.sh` (experiment arms).
- Research: `docs/research/real-world.md`, `docs/research/papers.md` (keep their [UNVERIFIED] tags).
  Also `docs/research/discrete-systems.md` and `docs/research/weighted-graphs.md` IF they exist when you start.
- Results (read-only): `/home/ttodorovski/diploma-sumo-runs/analysis/pilot31/runs.csv` (Centar+Karposh pilot,
  columns: arm, seed, amb_duration, bubble_signals_used, ...), and run logs
  `/home/ttodorovski/diploma-sumo-runs/out/{sl_2.2,slrr_2.2}/<arm>/s<seed>/log` (line "amb0: duration = N s",
  "bubble: N signals used"; ambulance arrival in tripinfo.xml, arrival="-1" means it never arrived).

## Known facts to explain (verify against the sources)
- Three thesis scenarios, siren (SUMO bluelight device: may pass red, cars form a rescue lane) in all:
  regular (no signal access), preempt (next signal green at a fixed distance, sweep 50/100/150/200/300/500 m),
  bubble (next 3 signals on the route + 1 ring of connected signals, activated when the queue ahead would take
  longer to clear than the ambulance needs to arrive, or within 120 m). Second test: same with live route
  replanning every 30 s (*_live arms, bubble_rr).
- Maps: Centar (8 signals, ~16 s/run), Centar+Karposh (185 signals, ~4 min/run), Skopje Lite (whole city,
  ~10 min/run). Demand from census; 2.2x scale is the AM-peak estimate.
- Centar, normal traffic, 20 seeds: bubble vs siren-only 8-12 s faster, not significant; vs no-siren 21-62 s
  faster, significant.
- Skopje Lite rush hour (2.2x, cars reroute every 300 s, folder slrr_2.2): regular never arrived (0/4: 2 stalled,
  2 SUMO crashes); bubble/preempt arrived in ~13-22 min. Few seeds; SUMO 1.28 segfaults in ~30% of these runs.
- bubble_plain used 0 signals because live replanning routed it around every signal (no signal penalty with
  preemption on), so it did not test the bubble.
- Research: real systems trigger on ETA (~30-46 s, ~250 m), no standard fixes a distance, no published work
  controls neighbouring signals (the bubble's ring) - that is the thesis's novel part.

## Suggested structure
1. The problem and the question  2. Tools (SUMO, TraCI, the road graph)  3. Maps and traffic demand
4. The ambulance: siren model and routing  5. The three controllers (with diagrams of preempt vs bubble rings,
and the trigger formula from bubble.py)  6. Experiment design (arms, seeds, metrics, fair comparisons)
7. Results so far (tables + figures)  8. What the research says  9. Pending: code review  10. Pending: crashes
11. Open questions and next steps  Appendix: glossary, CLI flags, file map.

When done, print the PDF path and page count.
