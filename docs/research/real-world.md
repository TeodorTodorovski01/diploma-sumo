# Real-world emergency-vehicle signal preemption: when and how far ahead

Method: web search plus page fetches. Several key pages blocked or timed out (FHWA HOP-24-019 PDF, ITS KRS, Brisbane/TMR pages, Hasselt PDF). Many claims below come from search-engine summaries of those pages, not the full text. They are marked [secondary]. Items marked [unverified] could not be confirmed. A single-source number is not a standard.

## Gaps found
- No vendor datasheet found for Emtrac, Iteris, Siemens, Econolite, Applied Information/Glance, HAAS Alert, LYT or Miovision. Their trigger distances are not verified.
- No MUTCD, NTCIP 1211/1202, NEMA TS2 or Caltrans text with a numeric EV trigger distance was found. The searches returned only railroad-preemption manuals (TxDOT, Ohio DOT). I believe EV preemption distance is a local configuration choice, but I have no source for that. Treat it as [unverified].
- No Dutch, German, Nordic (except Finland) or UK TfL "blue light" source with distances was found. A Leeds UTMC page (UK) is the only UK hit.

## 1. Deployed systems and what triggers them
- GTT/3M Opticom, infrared. Detection is line-of-sight. A phase selector estimates distance from signal strength. A patent says the emitter is detectable from over 2,500 ft (about 760 m) away. Another source says strobe range may be limited to a few hundred feet. The trigger is therefore a detection range, not an ETA. Sources: "Optical traffic preemption detector", US 5,202,683 (https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5202683); "Traffic signal preemption", Wikipedia (https://Www.Wikipedia.org/wiki/Opticom_System). The 2,500 ft figure is a patent claim, not a product spec [secondary].
- Opticom GPS. This is the best-documented case: an ETA-based trigger. Each intersection approach is mapped by GPS trace or map database and given a programmed time of arrival (PTA). The vehicle's ETA (VETA) is computed from position and speed. Preemption is requested when VETA <= PTA, provided the vehicle is on an approach track and heading toward the intersection. A "Minimum Preempt Point" forces the request regardless of ETA. Source: "Automatic determination of traffic signal preemption using GPS, apparatus and method", US 6,243,026 B1 (https://patents.google.com/patent/US6243026).
  - Example settings for one approach: Minimum Preempt 30 s / 820 ft; Standing queue extension 20 s / 945 ft; Hold for next vehicle 10 s / 472 ft; Direction Trip Point 656 ft; Lost-signal timeout 10 s. The patent gives about 200-300 m as an exemplary minimum-preempt distance. It also gives example PTAs of 29 s and 46.5 s. These are example screen values, not defaults.
- Queensland/Brisbane "EVP" (Transmax). CAD plus vehicle GPS plus traffic-management data estimate the time to reach the next signals. Lights are turned green before arrival "which allows time for any existing queues to clear". The trigger is therefore ETA-based and queue-aware by design. Source: Queensland TMR and Brisbane City Council EVP pages, as quoted in a search summary [secondary] (https://www.tmr.qld.gov.au/safety/road-safety/emergency-vehicle-priority; https://www.brisbane.qld.gov.au/traffic-transport/traffic-management/emergency-vehicle-prioritisation). Both pages returned 403/404 when fetched.
- Finland (Fintraffic). A national system detects EV location and switches the lights ahead of it to give "a sequence of green lights from one signal to the next". Lights return to normal afterwards. The pilot covered about 700 intersections and 300 vehicles. The article does not give distance or ETA. Source: Fintraffic, "Emergency vehicles get priority green lights throughout Finland", 2 Feb 2026 (https://www.fintraffic.fi/en/news/emergency-vehicles-get-priority-green-lights-throughout-finland-getting-help-its-destination).
- UK. A Leeds UTMC report says UK practice is normally a simple fixed green-wave progression started manually from the fire station. Bus requests there come from an entry line 50-250 m from the signal, which is a bus analogy only. Source: "The UTMC Programme", Univ. of Leeds ITS (https://www.its.leeds.ac.uk/projects/spruce/utmc1rev.html) [secondary; date not seen].
- Other vendors (Emtrac, HAAS Alert, LYT, Miovision, Swarco, Dynniq/Yunex): not verified. Do not cite them for trigger values.

## 2. Typical trigger distances and ETAs, and standards
No standard found. Real values are per-approach local configuration; the GPS patent describes exactly that design (per-approach PTA and mapped tracks).
Related academic finding: a Hasselt University microsimulation found long-range priority requests are key to effective preemption. Its average EV travel-time gain was about 28 s, with up to about 48 s delay to conflicting traffic. Source: Hasselt document server PDF (https://documentserver.uhasselt.be/bitstream/1942/47277/1/d9dab0bc-5b59-4126-acea-0c8bdbe1eefc.pdf) [secondary; fetch failed, authors and year not seen].

## 3. Single signal or several ahead
- Opticom GPS patent: a "Direction Trip Point" lets the vehicle's intended turn be broadcast so the next nearby intersection around a corner can preempt early. Each intersection preempts by its own ETA, so the multi-signal effect arises from independent per-signal ETA triggers. Source: US 6,243,026.
- Queensland: signals "on the approach" are changed in advance, per ETA to "the next set of traffic lights" [secondary]. Statewide scale reported in 2016: over 1,550 intersections, 346 ambulances, 70 fire trucks (Qld Parliament speech, M. Bailey, 9 Nov 2016) [secondary].
- Finland: sequential greens along the route (see section 1).
- Research on corridors: a Penn State/UMD/UVA thesis on congestion-aware dynamic offsets reports a 31% travel-time reduction vs no preemption and 13% vs per-intersection preemption (search summary [secondary]; exact title and year not confirmed). A 2026 paper, "Emergency Vehicle Preemption Strategies using Machine Learning to Optimize Traffic Operations", arXiv:2605.13814 (https://arxiv.org/abs/2605.13814), sets trigger times at several downstream intersections from detections, signal state and ERV location. It reports "near-optimal ERV travel times" with minimal impact on conflicting traffic. The abstract gives no numbers.
- No source found giving how many signals ahead real deployments look. I found no "3 deep" practice.

## 4. Queue clearance and side streets
- Queensland: green is set before arrival specifically so queues clear [secondary].
- Opticom GPS patent: "standing queue extension" (20 s / 945 ft in the example) extends the preempt window when traffic is queued. It also has "hold for next vehicle". Bus queue-jump early green is "a few seconds". Source: US 6,243,026.
- MLEVP (arXiv:2605.13814, 2026): "clears downstream queues in advance" while limiting delay to conflicting traffic. This is research, not deployment.
- Side streets: conflicting approaches are held red during preemption (standard behaviour). No source found for deliberate control of neighbouring intersections beyond the route. Treat as [unverified].

## 5. Measured results
- Houston (1991-92 deployment): average EV travel time down 16% in one district and 23% in the other. Source: ITS KRS 2002 entry (https://www.itskrs.its.dot.gov/2002-b00227) [secondary; match of this URL to Houston not confirmed].
- Denver (1978 study): response times down 14-23%, about 70 s saved per route with 3-6 signals (ITS KRS) [secondary].
- Pittsburgh region (2023): 37 audible preemption systems within a broader program, response times down 14-23% (https://www.itskrs.its.dot.gov/2023-b01807) [secondary; fetch failed].
- Seminole County FL (2025): cellular-based system, average 90 s response-time reduction (https://www.itskrs.its.dot.gov/2025-b01994) [secondary].
- Fairfax US-1: 30-45 s saved per intersection (FHWA 2008 safety brief via search summary) [secondary].
- Queensland Gold Coast: EV travel time reductions up to 26% (Qld Parliament written answer) [secondary]. About 650 green signals per week for 20 vehicles [secondary].
- Crashes: St. Paul MN, EV crash rate down 71% (1977 study; small counts, FHWA safety brief 2008 says treat with caution) [secondary]. Plano TX: 2.3 intersection crashes per year to under one per five years [secondary]. Panasonic vendor study (2025): red-light running by EVs 24% with preemption vs 49% without (vendor source).
- Effects on general traffic: FHWA-RD-99-070, "Evaluation of Emergency Vehicle Signal Preemption on the Route 7 Virginia Corridor" (https://rosap.ntl.bts.gov/view/dot/35851). CORSIM simulation, 3 coordinated intersections. Average travel time of other traffic up 1.6% (abstract) or 2.4% (ITS KRS summary). The two figures conflict and were not reconciled. Springer paper s13369-019-03913-8 says multiple preemptions in peak hours worsen queues and delay for general traffic (https://link.springer.com/article/10.1007/s13369-019-03913-8) [secondary].
- Recovery/transition: the FHWA 2008 brief warns congestion may worsen before traffic returns to normal [secondary]. No quantified recovery time found. TxDOT's railroad manual says recovery usually serves the longest-waiting movements first (https://www.txdot.gov/manuals/rrd/rpm/interconnected-crossing-design/traffic-signal-phasing.html). That is railroad preemption, only an analogy.
- Simulation-only claims: Toronto connected-vehicle simulation 43-51% reduction (2018) [secondary]; 2025 predictive preemption simulation 39 s average saving [secondary]. Simulated gains are larger than field gains.

## Table: trigger values found
| Value | System / source | Type |
|---|---|---|
| >2,500 ft (~760 m) detectable | Opticom IR patent US 5,202,683 / Wikipedia | detection range, claim |
| "few hundred feet" | strobe preemption, patent text | detection range |
| 30 s / 820 ft (~250 m) minimum preempt | Opticom GPS example, US 6,243,026 | ETA/distance, example |
| 29 s and 46.5 s PTA | same patent | ETA, example |
| 200-300 m minimum preempt point | same patent | distance, example |
| 20 s / 945 ft standing-queue extension | same patent | ETA/distance, example |
| 10 s / 472 ft hold for next vehicle | same patent | ETA/distance, example |
| 656 ft (~200 m) direction trip point | same patent | distance, example |
| 50-250 m entry line (buses) | Leeds UTMC | analogy only |
| ETA to "next set of lights", queue-clearing lead | Queensland EVP | ETA, no number |

## Implications for the thesis
- Real systems are ETA-based per approach, or fixed-range for IR. A 50-500 m sweep (scenario b) brackets the 200-300 m and 250 m values seen in the patent. Consider also reporting the sweep as ETA (about 5-40 s at urban speeds) so it maps to the 29-46 s PTA examples.
- The sweep should probably show a plateau: too short leaves the queue unflushed, too long holds side streets for no gain. Hasselt's "long-range requests are key" supports testing the upper end.
- Queue-aware lead time (Queensland, the patent's queue extension) is the closest real analogue of scenario (c). Your queue-vs-arrival trigger is defensible, but it is a research-level idea, not a documented standard.
- Scenario (c) looks several signals ahead plus neighbours. I found no real deployment documented at "3 deep". Corridor-level research (31%/13% thesis, MLEVP) supports multi-signal triggers. Present (c) as research-informed, not as practice.
- Scenario (a) (siren, may pass red) corresponds to no-preemption baselines. Field gains over it are about 14-26% in travel time; use that as a plausibility band for your results. Simulation papers claim 40-50%, so a result in that range deserves scrutiny.
- Report cost to other traffic, not only ambulance time. Literature shows about 1.6-2.4% added travel time on a corridor, and worse in peak hours. Measure side-street delay and recovery time after the ambulance passes, since no quantified recovery data exists. That is a gap your work can fill.
- Report crash or conflict proxies (red-light runs, hard braking) if SUMO output allows. Real evidence is 71% (small sample) and the vendor 49% to 24% red-running figure.
- Cite the thesis claims about real systems carefully: most figures here are from search summaries. Verify the key ones against the primary reports (FHWA-RD-99-070, ITS KRS entries, US 6,243,026) before citing.

## 7. How real systems stop an endless hold (searched 2026-12-18)
- No standard 30 s / 60 s cap. Holds end on events, with a long safety timer behind them.
- GPS preemption patents (US 6,243,026, US 5,986,575): call dropped when no position update for ~10 s
  ("lost signal"), and an intersection timer drops the call when the vehicle shows no motion for a set
  period; in-vehicle backup timer example 2 min. "Hold for next vehicle" 10 s.
- Other vendor patent (US 7,327,280): "max-latency" ~6 s between messages before a vehicle counts as inactive.
- Controllers: a "Max Presence" preempt timer drops a call that stays on too long (UNR thesis, core.ac.uk
  519739199; value not found) [UNVERIFIED value]. FHWA: preemption can extend green "up to a preemptive maximum".
- Exit: TRB 2007 (doi 10.3141/2035-18) - longer exit transitions work better at high volume.

## 8. How far drivers hear a siren (searched 2026-12-18)
- In-car audibility: road noise at 60 km/h masks a siren until ~100 m; with AC and radio on low ~30 m
  (Canberra Times summary of an unnamed Australian study) [secondary, UNVERIFIED primary].
- Drivers with windows closed located the siren correctly only 26% of the time (US DOT 1977, via JEMS) [secondary].
- A siren must be ~10 dB above cabin noise to be noticed (Fire Engineering) [secondary].
- Used: SUMO default `--device.bluelight.reactiondist 25` (was 150, see crash-investigation.md).
