# Methods and statistics audit: generation 3 results and the generation 4 plan

Date: 2026-12-21. Auditor role: simulation methodologist and statistician.
Data and code were treated as read-only. Every number below marked **[measured]** was computed by the scripts in this folder from the raw runs or the analysis CSVs. Anything else is labelled **[opinion]**.

**Method.** The audit applied six skills: quantify-sumo-run-to-run-variability, validate-congested-scenario-results-against-teleport-artifacts, statistical-power, experimental-design, statistical-analysis and peer-review.

**Scripts and outputs** (all in this folder; run with `~/diploma-sumo/venv/bin/python`):

| Script | Question it answers | Output |
|---|---|---|
| `a1_pretreat_routes.py` | Is the state identical at 899 s? When do arms diverge? Does the ambulance drive its planned route? | `a1_pretreat_routes.csv` / `.out` |
| `a2_warmup.py` | Is there a steady state at t = 900? (MSER-5 and drift) | `a2_warmup.out` |
| `a3_stats.py` | Noise floor, required n, independent Wilcoxon re-check, Holm, examiner car-cost recompute, ICC proxy | `a3_stats.out` |
| `a3b_icc.py` | ICC proxy without the runaway TEQ arm | `a3b_icc.out` |
| `a4_teleport.py` | Ambulance stops resolved by teleport; headline re-test without those seeds | `a4_teleport_runs.csv` / `.out` |
| `a5_carwindow.py` | Does car cost depend on the time window? | `a5_carwindow.out` |
| `a6_shiftpower.py` | Required seeds for a seeds × departure-shift design; robust-test power | `a6_shiftpower.out` |
| `a7_hl.py` | Hodges-Lehmann estimates, Walsh 95% / 90% CIs, TOST at ±30 s | `a7_hl.out` |

The venv has numpy and pandas but no scipy or statsmodels. t quantiles therefore use a Cornish-Fisher approximation (good for df ≥ 8), and the Wilcoxon checks use exact sign-flip enumeration.

---

## 1. Summary

- **Generation 3 is sound where it matters most.**
  - Pairing by seed (common random numbers, CRN) is valid. The state is identical up to 899 s in all 380 runs.
  - The ambulance-time headline holds up. Bubble3 and p500 both beat regular by about 90 s. The size changes by no more than 8 s when teleport-affected seeds are removed.
  - The Wilcoxon code is correct.
- **Three analysis errors change what can be claimed:**
  1. The car-cost window depends on the treatment and on which arms are included (§3, E1).
  2. The Holm family was never defined in advance and keeps growing (E2).
  3. The power statement in the earlier synthesis was wrong (E4).
- **The examiner's car-cost claim:** the number reproduces, but the inference does not hold up (§2.6).
- **The generation 4 plan:** items P, S, X and D are correctness and honesty fixes and should be built. Item H, the departure-shift method, cannot deliver what it promises as written: "~200 paired runs" carry the information of only about 26–43 independent seeds (ICC proxy 0.4–0.75). Item E is likely to come out underpowered and exploratory unless the hotspot junctions are re-chosen and checked against set-B routes first.

**VERDICT: APPROVE WITH CHANGES**

---

## 2. Findings, checklist by checklist

### 2.1 Initialisation bias at t = 900 [measured, a2]
- **Running vehicles never settle.** The count rises by a median 0.85 veh/s from 900 to 2400 s (seed 23: 3905 at 900 s, 5380 at 2400 s). MSER-5 on running vehicles puts its truncation point near the end of the search range in 17 of 19 seeds (median 2215 s of 2400). That is the textbook sign of a non-stationary, still-loading system.
- **Mean speed does settle.** MSER-5 on mean speed truncates at a median of about 580 s, and speed changes by only −2.3% between 900 and 1800 s.
- **Conclusion.** This is a *terminating simulation of a loading peak*, not a steady-state system. No warm-up truncation should be applied, and "warm-up bias" is the wrong frame. CRN makes the transient identical across arms, so within-seed comparisons are unbiased. The thesis should describe the scenario as "ambulance dispatched into a loading AM peak".
- **Consequence for H.** Running vehicles grow by a median +7.7% between t = 900 and t = 1035, the full 135 s shift range. Departure shifts are therefore **not exchangeable replicates**: later shifts meet heavier traffic. Shift must be a fixed effect, and the estimand is "averaged over departure time".

### 2.2 Validity of pairing by seed [measured, a1]
- **Pre-treatment identity holds everywhere.** The `summary.xml` lines for t < 900 (wall-clock attribute removed) are byte-identical to ns20/regular in **all 380 runs** (about 360 of them are non-reference runs; the rest are ns20/regular itself). That covers the ns20, b3, pd, dyn20 and live3 batches, which were run at different times.
  - The SUMO configurations are identical across batches apart from paths and ports.
  - Arms first diverge from regular at a median of 1082 s (earliest 902 s), so divergence is caused by the treatment.
  - This is the real evidence for determinism. `out/b3s33` is a *copy* (same `clockBegin`), not a rerun, and proves nothing.
- **CRN pays off strongly.** The between-seed SD of trip time is about 360–380 s, while paired SDs are 74–119 s. Between-arm correlations are 0.94–0.98, and the variance-reduction factor (VRF) is 17–45×.
- **Route divergence: the examiner's "0/20 routes match" is a sampling artefact.** In all 220 static runs (ns20, b3, pd) the driven edges are an exact subsequence of the planned route, with **zero foreign edges**. The apparent mismatch comes from 1 Hz FCD sampling skipping short edges. Static arms really are static. Live arms (dyn20, live3) do leave the planned route, as designed.
- **Seed selection rule.** The rule (≥ 5 signal nodes on the fastest path, counted before simulating; route seed = seed + 2) is independent of outcome. Good.

### 2.3 Run-to-run noise and required replications [measured, a3/a6/a7]

| Contrast (trip time) | n | Mean diff | Median diff | Paired SD | Robust SD (MAD) | HL (95% CI) |
|---|---|---|---|---|---|---|
| LSRT − regular | 19 | −95.7 | −95 | 74.4 | 69.7 | −97.8 [−131, −54] |
| p500 − regular | 19 | −95.3 | −89 | 119.4 | 109.7 | −88.5 [−140, −43.5] |
| LSRT − p500 | 20 | −1.1 | −5 | 86.6 | **23.7** | −2.5 [−16.5, +33] |
| LSRTEQ − p500 | 20 | not computed | not computed | not computed | not computed | −7.0 [−31, +10.5] |
| PD − p500 | 20 | +6.3 | +0.5 | 110.2 | 28.9 | +5.5 [−12, +37] |

- **Paired t-test, required independent seeds (80% power, α = .05 two-sided):**
  - LSRT − p500: 591 seeds for a 10 s effect, 150 for 20 s, 68 for 30 s.
  - LSRT − regular: 437 / 111 / 51.
  - At α = .05/3 (a family of 3): 789 / 200 / 91 for LSRT − p500.
  - The minimum detectable effect (MDE) at n = 19 is 59 s for LSRT − p500. The examiner's "~590 seeds for 10 s" is **confirmed**. The earlier "~290" used a CI half-width formula, not power.
- **The tails are heavy, and only for the bubble-vs-preemption contrasts.** The SD of LSRT − p500 is 3.7 times its MAD-based SD: a few gridlock seeds dominate it.
  - A rank test is far more efficient. Resampling the observed LSRT − p500 residuals, Wilcoxon power at a 20 s shift is 0.34 / 0.61 / 0.73 / 0.90 at n = 20 / 40 / 60 / 100. The paired t-test manages 0.09 / 0.19 / 0.28 / 0.45.
  - Caveat: this is resampled from only 20 residuals, so it is approximate.
- **Equivalence.** In-sample, LSRT vs p500 is equivalent within ±30 s by Hodges-Lehmann (HL) TOST: 90% CI [−14, +20.5]. LSRTEQ ([−26.5, +4]) and PD ([−10, +27.5], close to the margin) vs p500 pass the same check. LSRT vs legacy does not ([−34.5, +3.5]).
  - **Caveat:** the ±30 s margin was chosen after seeing the data, and set A is the design set. This is an in-sample *estimate*, not a confirmatory equivalence claim. It is more informative than "not significant", and generation 4 must fix the margin in advance (rec. 9). (Ties are handled approximately: the exact no-ties null is used.)

### 2.4 Teleport sensitivity of the headline [measured, a4]
- **`--time-to-teleport` is the default 300 s, the same in all arms.** That is longer than any red in the network: the longest continuous red over the 123 static tlLogics is 69 s **[measured]**. So teleports are not manufactured by ordinary red waits.
- **Teleports are rare.** A run has 26–32 teleports in total (median), and in-window teleports are a median **0.37%** of in-window arrivals. That is below the 2% level the teleport skill treats as invalidating.
- **The baseline has one non-physical trip.** In **regular s33 the ambulance itself teleported** after a 300 s jam (`amb0`, jam, t = 2314), so that baseline trip time is not physical.
- **Teleport-resolved stops.** These are stops that ended within 15 s of a teleport on the ambulance's own route. They were found in s30 (p500, LSRT, LSRTEQ and PD, 144–164 s each), s33 (regular, 300 s) and s6 (legacy, 299 s). This detector is a lower bound: it misses the s33 LSRT case documented in `unsignal/findings.md`.
- **The headline holds without seeds 6, 30 and 33:**

| Contrast | Median, all seeds | Median, clean seeds | Wins (clean) |
|---|---|---|---|
| LSRT − regular | −95 | −92.5 | 14/16 |
| p500 − regular | −89 | −88 | 13/16 |
| LSRT − p500 | −5 | −4 | 10/17 |

  The correlation between the trip-time difference and the difference in in-window teleports is −0.21 (LSRT − regular) and −0.03 (p500 − regular). Verdict: the headline is not a teleport artefact.
- **Running with `-1` was not tested here** (no runs exist). Per the teleport skill, `-1` risks survivorship censoring, so it belongs in a diagnostic sweep, not as the primary setting.

### 2.5 Correctness of `analyse_all.py` [measured, a3]
- **`wilcoxon_exact` is correct.** It is the exact conditional distribution on midranks with zeros dropped. It matches an independent sign-flip enumeration to six decimals on four contrasts (p = 0.002464, 0.015457, 0.116280 and 0.819420).
- **The Holm arithmetic is correct**, but the family definition is not (E2).
- **The bootstrap is a percentile bootstrap of the median** with B = 10 000, applied to n = 19 discrete, tied differences. Coverage is poor, and it reports a different estimand (the median) from the one Wilcoxon tests (the pseudo-median, i.e. HL).
  - Example: bubble vs regular stopped time has median −69 and mean −23, and its "CI" [−89, −38.5] excludes the mean (E3).
- **The common car window is endogenous** (E1). See §2.6.
- **Censoring.**
  - Non-arrival runs are excluded from "valid" (bubble s26).
  - Crashed runs (s15: regular, bubble2, LSR) are dropped.
  - There is a sensitivity check with non-arrival set to 2700, but no rule set in advance (E8).
- **Flagged runs are kept in the statistics** (≥ 10× the median teleport count: bubble, bubble2 and TEQ on s6, s23, s33). That is correct practice, and it is why the SDs are heavy-tailed.

### 2.6 Car-cost metric and the examiner's claim [measured, a3/a5]
- **Every run ends exactly 301 s after the ambulance arrives** (216 of 216 valid runs). `window_end` is the minimum end time over all arms present for a seed. That makes it equal to *the fastest arm's ambulance arrival + 301 s*, which has two consequences:
  - the car window depends on a treatment outcome;
  - the car window changes whenever an arm is added or removed.

  Measured: 19 of 20 seeds have different regular-arm windows in the static and live reports. Seed 1 regular "arrivals in window" is 8759 in one report and 9245 in the other. The window also cuts off the queue recovery after the pass.
- **Examiner recompute (LSRT − regular, n = 19):**

| Metric | Mean diff | 95% CI | Wilcoxon p | Holm p within 5 car metrics |
|---|---|---|---|---|
| Arrivals in window | **−19.58** | bootstrap [−32.7, −6.8]; t [−34.1, −5.1] | 0.015 | 0.062 |
| Mean speed (m/s) | −0.0178 | bootstrap [−0.035, −0.001]; t [−0.036, +0.001] | 0.073 | 0.22 |
| Halting cars | +6.4 | [−0.4, +13.3] | 0.11 | 0.23 |
| Mean wait | **lower** for LSRT, −0.0027 | | 0.004 | 0.02 |

  The examiner's numbers **reproduce exactly**. But:
  1. The cost does not survive Holm even within a 5-metric car family, let alone the 32-test family.
  2. It is −0.27% of window arrivals.
  3. Its correlation with the teleport difference is −0.53, so part of it occurs in gridlock-type episodes.
  4. The metrics disagree in direction: mean wait improves while arrivals worsen.
  5. It depends on the window. In fixed windows of 900–1800 s and 900–1875 s (1875 s is the latest time every run reaches), LSRT − regular arrivals are about 0 (+0.5 [−7.6, +8.7] and −1.3 [−13.3, +9.8]). In 900–1800 s, **p500 shows a "significant" +7.8 [+0.8, +16.2]**, so the choice of window alone can produce significance in either direction.
  6. In the late window (1800 s to the common end) LSRT is consistently worse: arrivals −24, speed −0.046, halting +20 [+1.7, +38.9]. p500 is not (−11 [−27, +4]).
- **Verdict on the claim.** A small, *lagged* car cost of LSRT is plausible: the direction is consistent in the late window, and p500 does not show it. It is **not established**. It came from choosing among windows and metrics after seeing the data, and the window itself depends on the treatment. It has to be re-tested with a metric and window fixed in advance on runs with a fixed end time.
- **Metric choice.** Network-wide means of halting count and speed dilute a local cost across about 5000 vehicles. `car_meanwait_mean` (summary `meanWaitingTime`) cannot be read as a cost and should be dropped. Better metrics:
  - per-vehicle time loss over a **matched cohort**. Vehicle IDs are identical across arms, and `tripinfo-output.write-unfinished` is already on;
  - arrivals in a fixed absolute window;
  - cross-street delay on held approaches.

### 2.7 Departure-shift design H: correlation within a seed [measured proxy, a3/a6]
- **The within-seed correlation cannot be measured directly**, because no shift runs exist.
- **Proxy.** The five bubble3 variants are small within-seed perturbations of the same seed. Taking d = variant − p500, a two-way decomposition (seed random, variant fixed) gives:
  - SD between seeds 82.8 s, SD within seeds 99.7 s, **ICC ≈ 0.41**;
  - 0.39 against regular.

  - Leaving out TEQ (runaway escalation on s23/s33, so not a small perturbation) gives ICC 0.42 (vs p500) and 0.46 (vs regular).
  - Using only the 3 closest variants (LSRTEQ, LSTEQ, LSRT) gives **0.67 and 0.75** (a3b).

  Caveat: controller variants are not departure shifts. A shift also changes signal-phase alignment and background load, so the true ICC could be higher or lower. Treat **0.4 as an optimistic planning value**; 0.7 is plausible.
- **What that implies:**
  - **Effective n.** 20 seeds × 10 shifts → n_eff ≈ 43 at ρ = 0.4 (ceiling S/ρ ≈ 49 however many shifts are added), and n_eff ≈ 26–29 at ρ = 0.67–0.75.
  - **Seeds needed for a 20 s effect** (80% power, LSRT − p500, ρ = 0.4): 150 at K = 1, 91 at K = 3, 79 at K = 5, 70 at K = 10 shifts per seed.
  - **Cost per run.** That is 150 / 273 / 395 / 700 runs per arm. Seeds are unlimited (the qualifying rule just needs a longer seed range), so **more seeds with K = 1 is cheaper than shifts for any ρ ≥ 0.2**.
  - Shifts are only worth it if seeds are scarce, or as a separate question: sensitivity to signal-phase alignment.
- **Correct analysis if shifts are used:**
  - **Clusters.** The seed is the cluster. Use a linear mixed model with a random intercept per seed (optionally seed:shift) and fixed effects for arm and shift, or a cluster bootstrap that resamples whole seeds. Simplest of all: average each seed over its shifts, then run Wilcoxon / HL on the seed-level differences.
  - **Never** run tests on 200 pooled runs as if they were independent.

### 2.8 The set A / set B plan [measured feasibility]
- **Set A was the design set.** L, S, R and T were tuned on it, and LSRT/LSRTEQ were picked as the best of five variants. Set-A effects for the chosen variant are therefore optimistic (winner's curse). That is fine for development, but they cannot be confirmatory.
- **Set B (20 seeds, 34–69) is frozen. Good. It is too small for the contrasts that matter.**
  - Precision: mean-based MDE ≈ 59 s vs p500; HL CI half-width ≈ ±25 s.
  - It can confirm superiority over regular / regular_X (effect about 90 s). It cannot confirm a 10–20 s difference between bubble4 and p500 or LSRT.
- **Seed pool.** Only 45 of seeds 1–80 meet the ≥ 5-signal rule. A and B use 40 of them, so a larger B needs screening seeds above 80.
- **Hotspots for E.** The E hotspots were chosen from set-A stops. Only s6 and s23 pass 247268795; s13, s22, s25, s29 and s33 pass cluster_293900281_3815654738. That is 7 of 20 set-A routes. If set-B routes rarely pass these junctions, E cannot be confirmed on B.

---

## 3. Errors in the current results

| # | Severity | Error | Effect on the thesis |
|---|---|---|---|
| E1 | **High** | **The car-cost window depends on the treatment and on the arm set.** Runs stop at ambulance arrival + 301 s, and `window_end` = the minimum over the arms present. Car metrics change when arms are added (19/20 seeds differ between the static and live reports), and the recovery after the pass is cut off. | Every car-cost statement is affected, both "no car cost" for p500 and LSRTEQ and the examiner's −19.6. Report them as provisional, fix the window to an absolute interval, and in generation 4 run every arm to a fixed end. |
| E2 | Medium | **The Holm family is "every comparison ever run".** It grew 7 → 28 → 32 as exploratory arms were added. That turned p500 vs regular from significant to Holm 0.069. The text says "Holm … in the family", but the code pools all families. | The method is conservative but has no definition fixed in advance. p-values of old contrasts move when unrelated arms are added. Declare a small confirmatory family; everything else gets CIs or FDR. |
| E3 | Medium | **The estimator does not match the test.** A percentile-bootstrap CI of the median (n = 19, ties) is reported next to Wilcoxon p-values, which test the HL pseudo-median. | The CIs can exclude the mean or behave oddly (bubble stopped time). Use HL with Walsh-average CIs (a7). |
| E4 | Medium | **The power statement ("~290 seeds for 10 s") is wrong.** The correct figure is 591 seeds at 80% power (789 at α/3). | Corrected, and the examiner was right. Add the HL/TOST equivalence result (LSRT ≈ p500 within ±30 s) instead of "not significant". |
| E5 | Medium | **The regular s33 ambulance teleported** after a 300 s jam, so that baseline trip time is not physical. Teleport-resolved ambulance stops also occur in s30 (4 arms) and s6 (legacy). | The headline holds (medians shift ≤ 7 s), but this must be disclosed and flagged (item D). |
| E6 | Low–Med | **The car metrics are blunt or uninterpretable.** `car_meanwait_mean` moves opposite to the others, and network means dilute local cost. | Replace with matched-cohort time loss and cross-street delay. |
| E7 | Low | **Censoring and crash handling is ad hoc**: no-arrival excluded (bubble s26), crashes dropped (s15 in 3 arms), 2700 s cap used for imputation. | Set rules in advance: rerun once, then treat as missing; non-arrival = worst rank. |
| E8 | Low | `paired_stats.csv` has duplicated `holm_p` / `holm_family_size` columns (header built after the dicts already gained those keys). | Cosmetic. pandas reads them as `holm_p.1`. |
| E9 | Info (review error, not a results error) | The examiner said the static routes differ ("0/20 match"). That is a 1 Hz FCD artefact; the driven edges are a subsequence of the plan in 220/220 runs. | Close examiner item 5. |
| E10 | Design | **In-sample selection on set A** (best of 5 variants). | Set-A numbers for LSRT/LSRTEQ are optimistic. Only a frozen B can confirm them. |

[opinion] **The signal-ops reviewer is right that the regular baseline never lets the ambulance pass a red.** That inflates every "vs regular" saving. The planned regular_X arm fixes it. I did not measure how large the inflation is.

---

## 4. Review of the generation 4 plan

| Item | Assessment |
|---|---|
| **P** (hold-safety fixes) | **Build.** It is a correctness fix. Verify it with *invariant checks* (no hold beyond its cap in any run, from `signals.csv`), not with a trip-time test. It changes trajectories only on seeds where the bugs fire (e.g. s23), so test P vs LSRT as non-inferiority. |
| **S** (takeover sequence) | **Build, for all preempting arms.** It changes p500 and LSRT, so generation-3 numbers for them are not comparable with generation 4. Re-run them with S, as planned. |
| **X** (honest baseline) | **Build.** regular_X becomes the main no-priority reference. Keep plain regular as a continuity arm. |
| **D** (teleport flags) | **Build.** Use the a4 detector logic plus an ambulance-teleport flag. Note that teleport-free subsets of *other* vehicles stay teleport-sensitive, so use matched cohorts. |
| **E** (dark-standby signals at hotspots) | **Build only after redesign.** The junctions were chosen from set-A outcomes, and only 7/20 set-A routes pass them. Choose them with a structural rule frozen on A, count B routes through them *before* running B (route geometry is pre-treatment), and analyse in the pre-defined stratum of routes that pass a junction. |
| **H** (shift method) | **Redesign.** 200 paired runs ≈ 26–43 effective seeds. Shifts are not exchangeable (traffic load +7.7% over 135 s). Use more seeds with K = 1 (a random shift per seed, the same for every arm). Run a small ICC pilot first if shifts are wanted. Analyse with seed as the unit. |
| **Car metrics in H** | Good list. Add a matched cohort, a fixed absolute window and a fixed run end. Drop `car_meanwait_mean`. |
| **Teleport sensitivity in H** | Keep 300 s as the primary setting. Add a sweep (600, −1) on a subset, with a check that the running count never freezes. |

---

## 5. VERDICT

**VERDICT: APPROVE WITH CHANGES**

Build P, S, X and D now. E and H must be changed as below **before** any set-B run, and the analysis plan must be registered in advance.

---

## 6. Recommendations for the generation 4 experiment design

1. **Arms (6 + 1 optional).**
   - regular_X (main no-priority reference)
   - regular (continuity with generation 3)
   - p500+S (state of practice)
   - bubble3_LSRT+S
   - bubble4_P(+S)
   - bubble4_PE(+S)
   - Optional, cheap: an oracle ceiling arm (ambulance alone, or all-green route), used to report "share of achievable gain".

   Only three contrasts are confirmatory (rec. 9). PD, legacy, letter contrasts and live-routing arms are exploratory.
2. **Run control.**
   - Run every arm to a **fixed end of 3600 s**, not ambulance arrival + 301 s.
   - Keep SUMO 1.28 and record the code commit and config hash per run.
   - Add automated quality gates before analysis:
     - t < 900 summary identical across arms for each seed (`a1_pretreat_routes.py` logic);
     - static driven route ⊆ planned route;
     - P invariant: zero holds above their caps.
3. **Seeds.**
   - Set A stays the development set (tuning allowed, nothing confirmatory).
   - Enlarge set B by screening seeds 81 to about 300 with the same ≥ 5-signal rule until there are **at least 80 seeds (target 100)**.
   - Why 80–100: with the pre-registered rank analysis (Wilcoxon / HL), resampled power for a 20 s difference vs p500 is 0.73 at n = 60 and 0.90 at n = 100 (a6). This is resampled from only 20 residuals, so it is approximate. A mean-based paired t-test would need about 150 seeds (§2.3). That is a further reason to make the rank analysis primary. Freeze and hash the list before any B run.
   - If compute allows only the existing 20-seed B: confirm against regular_X only, and report everything against p500/LSRT as estimation (HL CI, TOST), not as tests.
   - Rough cost: 6 arms × 80 seeds ≈ 480 runs, about 0.5 CPU-h each at the 3600 s end. That is roughly 30–35 h at 8 parallel.
4. **Departure shifts.**
   - Do not count shift runs as replicates.
   - Main design: K = 1, with **one shift per seed drawn at random from {0, 15, …, 135} s** and used by every arm (CRN on seed × shift). Each seed stays independent, and the estimand averages over departure time.
   - Optional pilot before B (about 80 runs, about 6 h): 10 set-A seeds × 4 shifts × {p500+S, bubble4_P}. It measures the real ICC and the phase sensitivity.
   - If shifts are used, every arm runs every shift, and shift is a fixed effect.
5. **Teleports.**
   - Keep `--time-to-teleport 300`, identical in all arms, as the primary setting. Report the teleport share of window arrivals per arm (currently 0.37%).
   - Item D flags: ambulance teleported; ambulance stop ended ≤ 15 s after a teleport on its route.
   - Sensitivity on 20 seeds × {regular_X, p500+S, bubble4_PE}: ttt 600 and −1, with a frozen-running-count check (survivorship). Report the car metric on the **matched teleport-free cohort** (vehicles teleport-free in both arms).
   - Never use −1 as the primary setting.
6. **Metrics, fixed in advance.**
   - **Primary (ambulance):** trip time (tripinfo `duration`). A non-arrival gets the worst rank.
   - **Secondary:** stops, stopped seconds, time loss, and a tail measure: the share of seeds with trip > reference + 60 s.
   - **Car harm, co-primary:** total time loss of the **matched vehicle cohort** (same vehicle ID in both arms, departing in [900, 3600), unfinished trips included via `write-unfinished`), plus arrivals in the fixed window [900, 3600].
   - **Mechanism:** cross-street delay on held approaches (edgeData per 60 s on approaches of controlled signals), spillback and queue length at E junctions.
   - Drop `car_meanwait_mean`. Network-mean halting count and speed are descriptive only.
7. **Analysis model.**
   - **Unit:** the seed.
   - **Primary:** seed-level paired differences (averaged over shifts if K > 1). Wilcoxon signed-rank p plus **Hodges-Lehmann estimate with Walsh 95% CI**.
   - **Sensitivity analyses:**
     - LMM `log(trip) ~ arm + shift + (1|seed)` (+ `(1|seed:shift)` if K > 1), or a cluster bootstrap resampling whole seeds;
     - a paired mean / t-test, to show how much the tails matter.
   - Equivalence questions use TOST on the HL 90% CI. Replace the percentile-bootstrap median CIs.
8. **Censoring and crashes, fixed in advance.**
   - Rerun a crashed run once with the identical config. It is deterministic, so a repeat crash is recorded as missing for that seed, in all arms of the contrast, and reported.
   - A non-arrival keeps the worst rank, with no 2700 s cap.
   - Flagged gridlock runs stay in.
9. **Multiplicity: a confirmatory family of 3, Holm.**
   - **H1:** bubble4_P vs regular_X, trip time (superiority).
   - **H2:** bubble4_P vs p500+S, trip time. Use equivalence by TOST at ±30 s, or superiority if that is the claim. Choose one before B.
   - **H3:** bubble4_PE vs bubble4_P, trip time, in the stratum of routes that pass an E junction (superiority).
   - **Car harm gatekeeper:** non-inferiority of bubble4_P and bubble4_PE vs p500+S on matched-cohort time loss, with a stated margin (e.g. +1%, or an absolute veh-h figure).
   - Everything else is exploratory: CIs plus Benjamini-Hochberg FDR. No more growing a "Holm over 32" family.
10. **Pass thresholds, fixed in advance.**
    - **P passes** if all three hold:
      - (a) zero cap violations in all runs; one violation means fix and re-run everything;
      - (b) vs bubble3_LSRT+S, the upper bound of the HL 95% CI on trip time is ≤ +15 s;
      - (c) the car non-inferiority test holds.
    - **E passes** if all three hold:
      - (a) H3 Holm p < .05 with HL ≤ −10 s in the stratum;
      - (b) cross-street delay at the E junctions is reported;
      - (c) the car non-inferiority test holds.
    - **S** is reported as an estimated cost per arm (seconds), not as a pass/fail test.
11. **Choosing the E junctions.**
    - Choose them on set A with a structural rule that does not use ambulance outcomes, e.g. unsignalised priority junctions whose major-road flow in regular_X exceeds X veh/h. Freeze the rule.
    - Before running B, count the B routes through the chosen junctions. Routes are deterministic from route seed = seed + 2 and are pre-treatment, so counting them does not peek at outcomes.
    - If fewer than about 15 B seeds pass a junction, screen more seeds for the stratum or declare E exploratory.
12. **Demand sensitivity** (exploratory). Run regular_X, p500+S and bubble4_P at ×1.5, ×1.9 and ×2.2 on 20 seeds. Variability peaks near capacity (CV peaks there), so report the share of gridlocked runs, not just the mean.
13. **Pre-registration.**
    - Before the first B run, commit and git-tag a `PREREG.md` containing: arms with code commit, seed list hash, shift rule, ttt, metrics, windows, estimators, the 3-test family, margins, pass thresholds, crash/censoring rules, and a stopping rule. The stopping rule is no adding seeds after looking, unless a group-sequential look was planned in advance.
    - Write the analysis script, dry-run it on set A, and freeze it before B is unblinded.
14. **Analysis code for generation 4** (as a new script, without editing the generation-3 code):
    - absolute window;
    - HL plus Walsh CI;
    - declared families;
    - matched-cohort car metric;
    - no duplicated columns;
    - quality gates from rec. 2.
15. **Generation-3 write-up.** Mark every car-cost number as provisional (E1), state the corrected power figure (E4), add the HL/TOST equivalence of LSRT and p500 within ±30 s (in-sample; margin chosen after seeing the data), and disclose the teleported regular s33 ambulance (E5) and the set-A winner's curse (E10).
