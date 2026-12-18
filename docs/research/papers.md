# EV signal preemption: literature notes (for SUMO / Skopje thesis)

Method note: web search plus abstract/landing-page fetches only. Several PDFs could not be parsed (e.g. arXiv 2109.03210 was binary, Springer and UMN pages blocked). Claims are limited to what abstracts/search excerpts show. Items marked **[UNVERIFIED]** came from a secondary description. No DOIs are given where I did not see one. The literature does NOT give a consensus "optimal trigger distance" or "optimal look-ahead depth"; that gap is itself a finding for the thesis.

## 1. Trigger strategies (fixed distance vs ETA vs queue-aware)
- Queue clearance is standard in railroad-preemption guidance: the clearance green must be >= the queue clearance time for the design vehicle (TxDOT Traffic Signal Operations manual, ch. 3 "Preemption Calculations", https://www.txdot.gov/manuals/rrd/rpm/chapter-3--preemption-calculations.html). A 2005 TRB paper notes there are no definitive guidelines for choosing that time (TRR 1856, https://journals.sagepub.com/doi/full/10.3141/1856-26; only the snippet was seen). This is the closest to the formula "headway x queued vehicles + start-up lost time". I did NOT find an EV paper that writes that exact formula; it is an engineering convention.
- Commercial/agency practice: timed "queue clearance" feature that clears the expected queue before the EV arrives, set per signal (City of Richmond BC, Route Preemption doc, https://www.richmond.ca/__shared/assets/Route_Preemption9281.pdf).
- Roy, Hunter, Saroj, Guin, "Emergency Vehicle Preemption Strategies using Machine Learning to Optimize Traffic Operations" (MLEVP), arXiv:2605.13814, 2026 (preprint, VISSIM, corridor). Learns trigger TIMES for several downstream signals from detections, signal state and EV position; goal is "proactive" queue clearing with near-optimal EV time and small conflicting-traffic delay. No numbers visible on the abstract page.
- Pospichal, diploma thesis, CTU Prague 2021 (https://dspace.cvut.cz/bitstream/handle/10467/95321/F3-DP-2021-Pospichal-Lukas-thesis.pdf): time-optimal preemption algorithm compared with distance/polygon-based triggers, studies the "sign-in distance" effect; SUMO+OMNeT++ setup per search summary. Values not read. **[partly UNVERIFIED]** Most direct match to scenario (b); worth reading in full.
- Jordan & Cetin (ordered VANET preemption) is described in arXiv:2109.03210 as preempting closely spaced signals in sequence so queues clear before arrival. **[UNVERIFIED, secondary]** The USDOT/Old Dominion report below is the primary source.
- Gap: no paper found sweeping fixed trigger distance 50-500 m. Your sweep is a contribution.

## 2. Corridor / multi-intersection
- Kamalanathsharma & Hancock, "Congestion-based emergency vehicle preemption", Virginia Tech / MAUTC report VT-2009-04, 2010, https://rosap.ntl.bts.gov/view/dot/25651. Plans for the whole route, adjusts offsets from measured queues. -31% EV travel time vs no preemption, -13% vs per-intersection preemption (simulation).
- Jordan & Cetin, "Improving travel times for emergency response vehicles: traffic control strategies based on connected vehicles technologies", Old Dominion Univ., report N14-15, 2014, https://rosap.ntl.bts.gov/view/dot/32548. VISSIM; optimises EV travel through signals; also V2V alerts to clear lanes. Search excerpts list "queue-length based preemption order" and "sequential preemption" strategies (findings not seen **[UNVERIFIED]**).
- Minnesota CTS, "Development of Dynamic Route Clearance Strategies for Emergency Vehicle Operations, Phase I", https://www.cts.umn.edu/publications/report/development-of-dynamic-route-clearance-strategies-for-emergency-vehicle-operations-phase-i (page blocked; per search excerpt: route-based sequential preemption gives 10-16% EV time reduction on longer/complex routes vs intersection-by-intersection **[UNVERIFIED]**).
- A Springer paper (Arab. J. Sci. Eng., s13369-019-03913-8, 2019/20, title/authors not retrieved) states most preemption work addresses isolated intersections and route-level dynamic preemption is under-studied **[UNVERIFIED]**.
- Why independent per-intersection preemption fails: no coordination, longer downstream queues in urban grids (excerpt via search; secondary).
- Look-ahead depth: no source found justifying "3 signals". Depth is generally set by spacing: closely spaced signals need earlier/ordered activation (patent literature notes long preemption windows when signals are far apart, USPTO 7116245). Your "3 deep" is an experimental parameter, not a literature value.

## 3. Neighbour / side-street control, "bubble"
- Patent literature (USPTO 5926113 and family) describes also preempting cross-street/adjacent signals before the EV arrives to clear traffic in its path; preempting only crossed intersections limits disruption. Patents, not peer-reviewed.
- EMVLight uses a pressure-based reward and a "spatial discount factor" (agents weight nearby intersections more), which is the closest academic analogue to a bounded-radius zone (Su et al., below).
- Shock-wave based preemption timing for adjacent intersections appears in the TRB literature (excerpt only, citation not captured **[UNVERIFIED]**).
- I found no paper that explicitly defines a "bubble" of route signals plus their neighbours. Treat the bubble as novel; frame it as a bounded-radius, queue-triggered extension of route-based preemption.

## 4. Routing + preemption; yielding / rescue lanes
- Su, Zhong, Chow, Dey, Jin, "EMVLight: a multi-agent reinforcement learning framework for an emergency vehicle decentralized routing and traffic signal control system", Transportation Research Part C 146, 2023 (arXiv:2206.13441). Joint dynamic routing (extended Dijkstra) and preemption. Up to -42.6% EV travel time, -23.5% average travel time vs benchmarks.
- Dai et al., "A bi-level dynamic emergency route planning system considering signal preemption control using CV technology", PLOS ONE, 2025 (PMC12088061). Hierarchical MPC; partial connected-vehicle penetration. Results not seen.
- Su, dissertation arXiv:2502.16449 (2025): EMVLight plus "Dynamic Queue-Jump Lane" (MAPPO lane clearing, ~-40% EV time).
- SUMO docs, "Emergency Vehicle Simulation", https://sumo.dlr.de/docs/Simulation/Emergency.html: bluelight device; with sublane model (--lateral-resolution > 0) traffic forms a virtual rescue lane; default reaction distance 25 m; probabilistic reaction (defaults 0.577/s near, 0.189/s far). Known issues: driveRedSpeed and speedmode reportedly ignored with bluelight in some versions (SUMO mailing list, GitHub issues) — verify on your SUMO version. No sublane means no rescue lane.
- Jordan & Cetin note the lane-clearing option works on multilane roads with room but is hard on congested narrow lanes (above report).

## 5. SUMO studies, metrics, gains
- Typical metrics: EV travel time, mean/ total delay of other vehicles, waiting time, cross-traffic delay. Reported EV gains: 31-43% (above); Leuven VISSIM study (Hasselt Univ. thesis, https://documentserver.uhasselt.be/bitstream/1942/47277/1/d9dab0bc-5b59-4126-acea-0c8bdbe1eefc.pdf): up to -37% EV time, conflicting delay up to +47.6 s; FHWA Route 7 CORSIM: +1.6% mean travel time for others (significant but small); VT dissertation: non-EV time +1.1-3.3%.
- Single-intersection RL with EVs (J. Supercomputing, s11227-021-04068-w): -2-16% average delay, -27-40% EV delay. **[title/authors not captured]**
- Replications: I could not confirm seed counts for any paper. Common practice in SUMO papers is a handful of seeds; use >=10-30 and report CI.
- Congestion dependence: no paper found that directly sweeps v/c. A 2007 TRB paper (TRR 2035, https://journals.sagepub.com/doi/10.3141/2035-18, excerpt only) reports a volume x transition-strategy interaction. Treat "preemption matters more under congestion" as a hypothesis to test; your own demand sweep would fill this gap.
- SUMO-specific peer-reviewed benchmarks with full numbers: few found; IJERT 2025 SUMO+TraCI paper reports only illustrative trends (low quality).

## 6. General-traffic effects and recovery
- Virginia VTRC report 08-CR9 (https://vtrc.virginia.gov/reports/all-reports/08-cr9) and project "Evaluation of Pre-emption and Transition Strategies for NVSTSS": recovery/exit strategy matters; controller type affects recovery. **[excerpts only]**
- Urban speed study (Teng et al., Oregon State Transportation Research Forum, https://journals3.library.oregonstate.edu/trforum/article/download/5171/6881/9581): peak-period and longer preemptions reduce speeds; transition time also hurts. **[excerpt only]**
- Nevada thesis: exit strategy, timing and preemption count strongly affect coordination disruption (excerpt).
- FHWA signal timing manual ch. 9 (https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm): hand-back to coordination should be designed explicitly.

## Key papers table
| # | Citation | Method | Network | Key result |
|---|---|---|---|---|
| 1 | Kamalanathsharma & Hancock 2010, VT-2009-04 | Congestion-based corridor offsets | Corridor sim | -31% vs none, -13% vs per-intersection |
| 2 | Jordan & Cetin 2014, N14-15 | Connected-vehicle preemption sequencing + lane clearing | VISSIM | Strategy depends on road type/congestion |
| 3 | Su et al. 2023, TR-C 146 (arXiv 2206.13441) | MARL routing+preemption | Synthetic + real maps | -42.6% EV, -23.5% avg time |
| 4 | Roy et al. 2026, arXiv 2605.13814 | ML-predicted trigger times, multi-signal | VISSIM corridor | Near-optimal EV time, low conflict delay |
| 5 | Pospichal 2021, CTU thesis | Time-optimal vs distance-based trigger | SUMO/OMNeT++ | Sign-in distance studied (values not read) |
| 6 | Su 2025, arXiv 2502.16449 | EMVLight + queue-jump lane | NYC | -40% EV (lane clearing) |
| 7 | Dai et al. 2025, PLOS ONE (PMC12088061) | Bi-level MPC route+preemption | Not seen | Not seen |
| 8 | Hasselt Univ. thesis (Leuven) | Preemption eval | VISSIM | -37% EV, +47.6 s conflicting |
| 9 | MnDOT/CTS Phase I | Route-based sequential preemption | Not seen | 10-16% on long routes [UNVERIFIED] |
| 10 | SUMO docs, Emergency | Bluelight + sublane rescue lane | SUMO | Mechanism; 25 m reaction default |
| 11 | VTRC 08-CR9 | Preemption recovery eval | Field/sim | Recovery strategy matters |
| 12 | TRR 2035 (10.3141/2035-18) | Transition strategies | Sim | Volume x strategy interaction |
| 13 | TxDOT preemption ch. 3 | Queue clearance time rule | Rail | Clearance green >= queue clearance |

## Implications for the thesis
- Scenario (b): the literature gives no accepted trigger distance, so the 50-500 m sweep is justified; also report the equivalent ETA (distance / speed) and compare with a queue-clearance time to explain the optimum.
- Compute the queue-clearance estimate as n_queued x saturation headway (~2 s) + start-up lost time (~2-3 s) vs EV ETA; this matches railroad queue-clearance practice, but cite it as an adaptation, not a published EV result.
- Scenario (c) trigger: activate when t_clear > ETA is consistent with "proactive queue clearing" (MLEVP) and queue-based ordering (Jordan & Cetin); no paper fixes the rule, so state it as a design choice and test sensitivity (safety margin 0, +5, +10 s).
- "3 signals deep" has no literature basis; treat depth (1, 2, 3, 5) as a sweep variable. Mention EMVLight's spatial discount as the analogue for bounded radius.
- The neighbour/bubble idea is not found in peer-reviewed work; the patents (preempting cross streets) are the only precedent. Claim novelty carefully ("to my knowledge").
- Add a recovery metric: track general-traffic delay for a window (e.g. 5-10 min) after the EV passes and report with the main delay metric (VTRC / TRR 2035 evidence that exit strategy matters).
- Scenario (a): enable sublane (--lateral-resolution) so bluelight rescue-lane works, and verify red-light passing works on your SUMO version (reported driveRedSpeed/speedmode issues).
- Run a demand sweep (low/medium/congested) and >=10-30 seeds with CIs, since "preemption matters more in congestion" is plausible but I found no direct evidence.
