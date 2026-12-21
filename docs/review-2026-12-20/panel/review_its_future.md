# ITS / C-ITS panel review: bubble3 and the road to generation 4

Reviewer role: ITS / C-ITS researcher. Sources: CONTEXT.md and the files it lists. **[opinion]** marks my judgement, not a measurement or a citation.

**What your data says (everything below builds on it):**
- **Signals are solved.** There was 1 stop in 169 signal visits, and loss at signal approaches is about 11 s/run.
- **All remaining stops are at `priority` junctions.** Yield queues on minor approaches cost 49 s/run. Spillback from a signal that bubble had *already* taken over costs 20 s/run. In 87% of long-stop seconds the ambulance is queued behind cars, and half of that is on one-lane edges.
- **Live rerouting** cuts stopped time from 96 to 44 s/run, but adds about 63 s per trip because the routes are longer.

## 1. Where bubble3 sits relative to the state of the art

**What is old.** Route-based sequential preemption is a 2003 idea. Kwon and Kim chose a route by congestion, then preempted the signals along it one after another. They got 10-16% less EV travel time than preempting each intersection alone (https://www.cts.umn.edu/publications/report/development-of-dynamic-route-clearance-strategies-for-emergency-vehicle-operations-phase-i). Central GPS-based preemption is deployed practice:
- **San Jose**, citywide, under $750k (https://www.itskrs.its.dot.gov/2018-b01302).
- **Cloud and cellular preemption:** Miovision Opticom (https://miovision.com/evp-deployment/) and the LYT whole-route pilot (https://govtech.com/public-safety/cloud-based-solution-clears-roadways-for-first-responders).
- **The Netherlands (Talking Traffic / iVRI)** is the closest analogue to p500 and bubble. All ambulances have been connected since 2021, and iVRIs give emergency services *absolute* priority (https://algoritmes.overheid.nl/en/algoritme/34151769, https://archief.nipv.nl/documenten/uitwerking-gezamenlijke-voorzieningen-talking-traffic-voor-hulpdiensten).

EV priority via V2X in SUMO dates back at least to Bieker-Walz et al., 2017 (https://elib.dlr.de/118034/1/SUMO2017_bieker_emergency_vehicle_final.pdf).

**Closest prior SUMO work: cite it and compare against it.** Oosterbos, Yang and Donkers (TU/e, 2022) simulate Eindhoven at city scale with cellular C-ITS (https://cvs-congres.nl/e2/site/cvs/custom/site/upload/file/cvs_2022/114.pdf):

| Service | EV result | Cost to other traffic |
|---|---|---|
| Signal priority | about 20% faster | |
| Rerouting background traffic away from the EV route | 23.7% faster | others 13.8% slower |
| Both together | 30.2% faster | |

The paper also cites "virtual traffic lights" at unsignalised junctions (Viriyasitavat and Tonguz, 2012), which is prior art for idea 1 below. It also reports a safety figure: in the Netherlands, nearly a third of the 165 priority-vehicle crashes in 2018-19 happened while crossing a red light.

**Research frontier.**
- **EMVLight** is multi-agent RL that couples EV routing with preemption and models whether an emergency lane can form. It claims up to 42.6% less EV travel time (https://arxiv.org/abs/2206.13441). A follow-up adds queue-jump lanes (https://arxiv.org/pdf/2502.16449).
- **Suo, Jayawardana and Wu** (IEEE T-ITS 25(6), 2024) use one CAV to hold back its followers so the EV can change lane. They report 9% on average and up to 25% (https://arxiv.org/abs/2312.10339).

**What is novel [opinion].**
1. The capped **ring**: cross streets are held red so they cannot feed the EV path.
2. More important, the **audited negative result**. A carefully engineered controller ties with plain 500 m preemption (CI [-39, +32] s), and the remaining delay sits away from signals: 61% of loss and 91% of stopped time.

Most EV-priority papers report "% faster than no priority" and never break the remainder down. I would frame the thesis this way: "signal priority recovers ~90% of signal delay and then saturates; the frontier is unsignalised junctions and queues."

**Skopje [opinion].** The city's control centre (TMCC) runs UTOPIA/SPOT adaptive control, with public-transport priority, on about 120 fibre-linked junctions (https://civitas.eu/mobility-solutions/intelligent-traffic-management-and-control-in-the-city-centre, https://www.ebrd.com/home/news-and-events/news/2014/ebrd-gives-skopje-the-green-light-for-tackling-traffic-congestion.html). A central EV priority request fed by ambulance GPS is the realistic deployment path for bubble3. It needs no roadside radio.

## 2. V2X warnings and "the signal broadcasts move aside"

**Standards.** Emergency Vehicle Approaching (EVA) is an EU C-ITS Day-1 service (C-Roads). The C2C-CC special-vehicle profile specifies it (https://www.car-2-car.org/fileadmin/documents/Basic_System_Profile/Release_1.6.10/C2CCC_RS_2005_SpecialVehicle_R1610.pdf). It has been piloted in Salzburg (https://www.salzburgresearch.at/en/2023/c-its-more-safety-for-emergency-vehicles/) and NordicWay3 (https://traficom.fi/sites/default/files/media/publication/NordicWay3_Evaluation_Results_TraficomSeries_26_2024.pdf). What is *invented* in your idea is giving a signal colour a new meaning.

**Penetration.**
- **Europe, built into the car.** VW reports 2-2.3M Car2X cars produced, and drivers must opt in (https://www.volkswagen-newsroom.com/en/press-releases/a-milestone-for-greater-road-safety-more-than-two-million-vehicles-produced-with-car2x-19909). Against an EU fleet of about 250M cars **[approximate, not sourced here]**, that is under 1%.
- **The EU mandate stalled.** The Council blocked the 2019 C-ITS delegated act (https://www.europarl.europa.eu/legislative-train/spotlight-JD21/file-intelligent-transport-systems-directive-review). In the sources I reviewed, the revised ITS Directive 2023/2661 sets no date for fitting V2X in cars **[unverified]**. Fleets renew over 15+ years.
- **North Macedonia.** The average car is about 19.4 years old, and over 80% of imports are used (https://scantv.al/english/lajme/rajoni/80-e-automjeteve-te-importuara-te-perdorura-ne-maqedonine-e-veriut--i28775). There is no national C-ITS. **[opinion]** Built-in V2X is about 0% now and low single digits by 2030-2035.
- **The realistic channel is phone apps.** Dutch ambulances have pushed alerts to Flitsmeister users since 2014 (Sireneradar). The national SPS programme adds TomTom, ANWB and Hyundai/Kia (https://tisa.org/something-new-in-your-car-in-the-netherlands-emergency-vehicle-warnings/). Waze and Stellantis cars get alerts via HAAS (https://haasalert.com/news/stellantis-safety-cloud); HAAS's effect figures are vendor claims.
- **[opinion]** Skopje could reach 10-30% of drivers via Google Maps/Waze by 2030-2035, but only if the ambulance service publishes vehicle positions.

**Do drivers comply?**
- Alerted drivers pull over sooner and slow down. They also look at the console more (FHWA-HRT-24-063, n=96: https://highways.dot.gov/media/49166; Swedish work: https://gupea.ub.gu.se/handle/2077/77614).
- Alert reliability between 60% and 95% did not change behaviour (https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11457467/).
- The best warning timing is still unknown (https://ojs.cvut.cz/ojs/index.php/APP/article/download/10448/7350/43545).

**How to model it honestly in SUMO.**
- **Baseline.** The bluelight device already has compliance knobs: `reaction-prob-near` (0.577/s) and `reaction-prob-far` (0.189/s) (https://sumo.dlr.de/docs/Simulation/Emergency.html). Report these as your baseline.
- **Why not `reactiondist`.** It is a property of the EV, not of each receiving car, and 150 m crashed SUMO 1.28.
- **Build the V2X arm in TraCI instead:**
  1. Mark equipped cars as a vType share p of 0, 10, 25, 50 or 100%.
  2. Each step, find equipped cars within range r of the EV: about 300 m for an app, up to about 800 m for ITS-G5.
  3. Add message latency (1-3 s for cellular, about 0.1 s for ITS-G5) and a sampled reaction time of 2-5 s.
  4. With compliance probability c, call `changeLane` toward the kerb (only where a lane exists), `slowDown` and `setLaneChangeMode`.
- **The "signal head" variant** is the same code, with the trigger zone set to the approach lanes of a signal that has been taken over. Do not pretend SUMO drivers read colours.

**Expected gain [opinion].** The stopped time is mostly a minor-road queue waiting for a gap in *major-road* traffic. Warning the queued cars does nothing when they have nowhere to go, and half those seconds are on one-lane edges. So lane geometry caps the gain, not penetration. I expect:
- 5-20 s/run at 100% penetration and 100% compliance.
- 0-5 s/run at realistic Skopje penetration.

Both are below what 20 seeds can detect (a 10 s difference needs about 290 seeds). Present this as a sensitivity surface, not a headline.

## 3. Gating around unsignalised bottlenecks, and signal-preferring routing

**Gating.** Perimeter gating is mature work: the Geroliminis-Daganzo macroscopic fundamental diagram, Keyvan-Ekbatani et al.'s feedback gating in Chania (https://repository.tudelft.nl/file/File_2eea2d70-da43-4a49-b656-ac8bae5a7bcf), and Kouvelas et al.'s data-driven version (https://research-collection.ethz.ch/bitstream/handle/20.500.11850/275867/2/Kouvelas_EtAl_TRB_2017.pdf). It controls how many vehicles accumulate in a whole network, not a single EV trip. Your ring is already a micro-gate.

**My assessment.**
- Gating only helps where a signal sits *upstream on the major road* that feeds the yield junction where the ambulance waits. Holding that signal red creates the gap.
- **The data looks weak here.** Only 3 of 26 long stops had a signal within 300 m downstream, and the worst hotspot edge (465617657) is about 2 km from any signal.
- **Cheap test before building anything:** for each long stop, measure the distance to the nearest signal upstream on the major road. If fewer than about a third are within 300 m, drop gating.
- **If you do build it,** cap the holds as R does. Holds over 35 s already go with +13.7 halting cars per signal.

**Routing.** Kwon and Kim, and EMVLight, both note that preemption changes which route is fastest (https://arxiv.org/pdf/2109.05429). Your data argues for a route cost that *avoids yield junctions* rather than one that *seeks signals*:
- Penalise turns through minor (`m`) links by their expected wait for a gap at the current major-road flow.
- Penalise edges with a history of stops.
- Treat preemptible signals as near-zero delay.

Replan only when a stop is *predicted*: the leader is below 2 m/s, or there is a queue on the next minor approach. That keeps the stop savings without the +63 s detours.

## 4. Top 5 ideas for generation 4 (ranked)

**1. Junction-level priority at the hotspot `priority` junctions** (the 49 s/run yield bucket).
- **Mechanism.** When the ambulance is queued on a minor approach, briefly hold major-road traffic so the queue drains. The version you can deploy today is an emergency-only signal, an established device (MUTCD: https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=716). Future versions are app or V2X "stop for EV" warnings, virtual traffic lights, or CAV gap creation.
- **SUMO.** Make the hotspot junctions traffic lights with per-link idle states. Major-road links get `O` ("off, right of way"). Minor links get `o` ("off, blinking, must yield"; https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html). That reproduces the priority junction while idle. Switch to red/green via TraCI only when bubble triggers. Check that the idle arm matches the baseline junction delays. The cooperative variant is `openGap`/`slowDown` on equipped major-road cars within about 100 m.
- **Pick hotspots on training seeds and evaluate on held-out seeds,** or you will overfit to jams that occur in one seed only.
- **Effect and credibility.** About 15-25 s/run **[opinion]**. Credibility is high for physical signals and medium for the cooperative variant, which you must label as imposed behaviour.

**2. Queue flush with a downstream-space check** (the 20 s/run spillback bucket).
- **Mechanism.** Green lead = startup time + n × headway, released only if the receiving edge has storage left. Check halting counts on route edges up to 300 m past the signal.
- **Effect and credibility.** 5-15 s/run, concentrated in 2-3 seeds. Credibility is high: this is classic EV-preemption queue clearance.

**3. Routing that avoids yield junctions and replans only when a stop is predicted** (section 3).
- **SUMO.** `setEffort` plus `rerouteTraveltime`.
- **Effect and credibility.** 0-30 s/run net; the risk is detour length. Credibility is medium-high.
- **Optional extension.** Reroute *background* traffic away from the EV route, as in the TU/e paper, and report the cost to other drivers.

**4. Penetration × compliance × latency sweep for EV warnings** (section 2).
- Report the results separately for multilane and one-lane edges.
- **Effect and credibility.** 0-20 s/run. Credibility is high as a sensitivity study and low as a headline claim.

**5. Evaluation harness.** This saves no seconds itself, but without it ideas 1-4 cannot be detected with fewer than about 290 seeds, so it has the highest credibility of the five.
- Common random numbers: identical demand in every arm, and the ambulance route frozen across arms.
- Paired analysis per junction encounter.
- Report the 339 s of teleport-resolved events separately.
- Add the SUMO `ssm` device to measure safety (time-to-collision TTC, post-encroachment time PET) around held signals.

**Speculative, not for this thesis:** EMVLight-style RL. It is impressive in papers but cannot be verified at your scale. Put it in future work.
