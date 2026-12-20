# Testing

## Unit tests

```bash
venv/bin/python -m unittest discover -s tests
```

7 tests: training checkpoints (`test_training.py`), census demand
(`test_demand.py`), traffic metrics and heat-map PDF (`test_smart_city.py`).
Not covered: `control.py` (edge costs, planning, preemption).

## Experiment protocol

The paired-arm harness is in `review-2026-12-08/`. It runs the repo's own
`scenario.py`; all output goes to a work dir.

1. `export S=<work dir>`
2. Run jobs: `echo "TAG ARM SEED [scenario args]" | xargs -L1 review-2026-12-08/job.sh`
   Arms: `stuck` (plain ambulance, SUMO fastest route, no priority), `regular` (bluelight +
   rescue lane, SUMO route, no priority), `fixed` (fixed preemption: green within 120 m),
   `bubble` (dynamic bubble), `fixed_plain` / `bubble_plain` (same, plain ambulance),
   `lNdM` (bubble with look-ahead N, depth M), `fNNN` (fixed preemption at NNN m),
   `bubble_sumo` (bubble on SUMO's route: signals only).
   Export everything to CSV: `python3 review-2026-12-08/collect.py $S/out DEST [--edges]`.
3. Summarise: `python3 review-2026-12-08/metrics.py $S/out/TAG` (needs scipy).

Bubble unit tests (`tests/test_bubble.py`) build a tiny net with `netconvert` and cover window sliding, the street
walk (unsignalised junctions, 1000 m guard), target states (route, ring, one-way fallback) and escalation 3/1 to 5/2
to 7/3 and the reset. Smoke: a bubble and a regular run on `--map centar --vehicles 1500` (~10 s each).

Checklist per batch:
- [ ] same seeds in every arm
- [ ] ambulance finished in every run (else count as did-not-finish)
- [ ] ambulance teleports = 0, total teleports under 1%
- [ ] report median, 95% CI and Wilcoxon p, not single runs
- [ ] report other cars' timeLoss and ambulance junction conflicts

Never run `training.py` without `--no-apply` during experiments: it rewrites
`centar/search_defaults.json`.

`tests/test_legacy_bubble.py`: ETA, trigger boundary (30 s minimum vs queue lead), queue on the ambulance approach only, two signals called at once, max presence then lockout, release through yellow (traci faked, tiny netconvert net).

`tests/test_bubble3a.py`: net shape and forward, untrained net (all logits negative) takes nothing early, per-seed
fitness ranks, tied costs, trainer command re-uses the regular run's demand. Equivalence check (by hand, newcentar
seed 101): `--controller bubble3a --bubble3a-weights none` gives the same tripinfo body and signals.csv as
`--controller bubble3 --bubble3-fixes LSRTEQ`.
