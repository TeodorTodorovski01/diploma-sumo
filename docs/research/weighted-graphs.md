# Weighted-graph theory behind the ambulance preemption project

Written from memory of the literature, with no live web check. References I am confident exist are listed with venue and year. Anything about details, page numbers or claims I could not confirm is marked **[UNVERIFIED]**. Check every DOI before it goes into the thesis bibliography.

## 1. Road networks as graphs

**Primal vs dual.** In the primal graph, junctions are nodes and road segments are edges. This is what SUMO exports and what Dijkstra/A* run on here. In the dual (line) graph, each road segment is a node and each allowed movement from one segment to the next is an edge. Porta, Crucitti and Latora (2006, Environment and Planning B 33(5):705-725) analyse the primal approach for urban streets. The dual-approach companion is arXiv:cond-mat/0411241. Boeing's OSMnx (2017, Computers, Environment and Urban Systems 65:126-139) is the standard tool for building and measuring primal street graphs from OSM. The Skopje network comes from OSM (`skopje.osm`), so OSMnx can compute the metrics in section 5.

**Turn costs.** In the primal graph a path cost is the sum of edge costs. That cannot express "left turn costs 20 s" or "this signal costs 35 s on the red phase". There are two standard fixes:
- Expand to the dual graph, so a turn becomes an edge with its own weight.
- Keep the primal graph and split nodes into per-movement copies.

Winter (2002, "Modeling costs of turns in route planning", GeoInformatica 6(4):345-361) treats this formally. The cost of turns and signals is a first-class modelling choice. It is not a detail.

**Signal delay as a weight.** Two options:
- Add a delay term to the edge entering the signalised junction.
- Add it to the turn (connection) between two edges.

The second matches how signals really work, since each movement has its own phase. A static delay such as half the cycle length is a common approximation (the HCM uniform-delay formula, Webster-type models). That is textbook material and I cite no single paper here. The project's "signal penalty" parameter is this term. Note that SUMO's own routing already adds a TLS penalty only if configured (`--weights.tls-penalty`, `--tls.actuated.jam-threshold` and related options in duarouter/sumo) **[UNVERIFIED: exact option names, check the SUMO docs]**.

**SUMO's network model.** SUMO builds networks in `.net.xml`:
- An *edge* is a directed road segment holding one or more *lanes*.
- *Junctions* connect edges through *connections* between lanes.
- Inside a junction, *internal lanes* (ids starting with `:`) carry vehicles along the connection geometry.
- Each connection has a *link index* inside its junction. The TLS state string (`GGrr...`) is indexed by link index.
- Routes are edge lists. Routing uses edge travel times, and the junction internals are only partially modelled.

Reference: Lopez et al., "Microscopic Traffic Simulation using SUMO", IEEE ITSC 2018. Details: https://sumo.dlr.de/docs/Networks/PlainXML.html and https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html. Behrisch et al., "SUMO - Simulation of Urban Mobility", SIMUL 2011, is the older overview.

Consequence for the project: the SUMO router sees edges, not signal phases. Signal delay only enters the route cost if the code puts it there, and that is why the penalty parameter matters so much (section 3).

## 2. Shortest paths on live weights

**Dijkstra** (1959, Numerische Mathematik 1:269-271, doi:10.1007/BF01386390). It is correct for non-negative weights, runs in O(E + V log V) with a Fibonacci heap and O(E log V) with a binary heap. It is the baseline.

**A\*** (Hart, Nilsson, Raphael 1968, IEEE Trans. Systems Science and Cybernetics 4(2):100-107, doi:10.1109/TSSC.1968.300136). It is optimal if the heuristic is admissible (never overestimates). It is also optimal without re-expansion if the heuristic is consistent. On road networks the usual heuristic is straight-line distance divided by the maximum speed on the network. Admissibility under live weights needs care: if an edge's travel time can fall below distance/vmax, for example through a preemption discount, the heuristic can overestimate and A* can return a worse path. Use vmax as the highest speed any edge can take, including the preemption case.

**Speed-up techniques.** For a city-sized graph (Skopje is thousands of edges) plain Dijkstra every 30 s is cheap, so none of these is needed. They are worth citing as context:
- Bidirectional search and ALT landmarks (Goldberg and Harrelson, "Computing the shortest path: A* search meets graph theory", SODA 2005 **[UNVERIFIED: page numbers]**).
- Contraction hierarchies (Geisberger, Sanders, Schultes, Delling, "Contraction Hierarchies: Faster and Simpler Hierarchical Routing in Road Networks", WEA 2008, LNCS 5038:319-333, doi:10.1007/978-3-540-68552-4_24). The preprocessing assumes static weights, so live weights break it. Customisable variants exist.
- Survey: Bast et al., "Route Planning in Transportation Networks", arXiv:1504.05140 (2015).

**Time-dependent shortest paths.** When edge weight depends on departure time, w_e(t):
- Cooke and Halsey (1966, J. Math. Analysis and Applications 14(3):493-498) gave a dynamic-programming solution.
- Dreyfus (1969, Operations Research 17(3):395-412) showed that Dijkstra still works if the network is FIFO (first-in-first-out): leaving later never lets you arrive earlier.
- Orda and Rom (1990, JACM 37(3):607-625) analysed the cases of waiting allowed, waiting not allowed and non-FIFO. Without FIFO and without waiting, the problem can become NP-hard or at least the label-setting property fails **[UNVERIFIED: exact complexity statement, check the paper]**.
- Kaufman and Smith (1993, IVHS Journal 1(1):1-11) applied this to vehicle-highway systems.
- Delling and Wagner (2009, "Time-Dependent Route Planning", in Robust and Online Large-Scale Optimization, LNCS 5868) survey the speed-up side **[UNVERIFIED: page range]**.

Relevant here: the project's replanner uses a snapshot of current edge times (a static graph recomputed every 30 s). That is not truly time-dependent routing. It assumes the weights stay the same while the ambulance travels. For a long route, weights on edges 5 minutes ahead are stale. Signal state is the worst case, since it changes every cycle.

**Non-FIFO effects.** A signal makes travel time a sawtooth function of arrival time. If you arrive just before green you pass at once. If you arrive just after red begins you wait up to the red duration. A vehicle arriving slightly later but on green can overtake one that arrived earlier on red. That is strictly non-FIFO if you model vehicles as independent. In practice, overtaking in the same lane is blocked, so physical FIFO is restored per lane. At the graph level, with a time-dependent signal delay, FIFO can still fail. If the project ever adds a time-dependent penalty (for example "red now means wait the remaining red"), check this first.

**Rerouting stability and oscillation.** When all vehicles reroute on the same live travel times, they can all leave the busy route at once, overload the alternative, and swap back next cycle. This is a known problem in dynamic traffic assignment. Peeta and Ziliaskopoulos (2001, Networks and Spatial Economics 1:233-265) survey foundations of DTA. Wardrop's user equilibrium (1952, Proc. Institution of Civil Engineers) is the fixed point. Practical damping methods are:
- Rerouting only a fraction of vehicles.
- Adding hysteresis (switch only if the gain exceeds a threshold).
- Smoothing the weights (exponential average).

SUMO's own rerouting device has a `period` and `adaptation-weight`/`adaptation-steps` smoothing **[UNVERIFIED: exact option names]**. For the thesis: with a single ambulance, oscillation among other vehicles is not the issue. The ambulance's own switching between two near-equal routes every 30 s is. Switching costs it a turn it may have to undo, so a threshold (switch only if the new route is more than X % faster) is cheap insurance.

## 3. Emergency-vehicle routing

Verified entries are listed below. Everything the first draft said in this section from memory was re-checked.

Web-verified entries (checked 2026-12-18 against publisher/index pages):

- Su, Zhong, Chow, Dey, Jin, "EMVLight: A multi-agent reinforcement learning framework for an emergency vehicle decentralized routing and traffic signal control system", Transportation Research Part C 146 (Jan 2023), 103955; arXiv:2206.13441 (doi:10.48550/arXiv.2206.13441). Treats EV routing and preemption as coupled: a time-dependent shortest path (an extended Dijkstra, edge times updated from live traffic) is re-solved as the EV moves, and decentralised RL agents set phases, with a spatial discount over neighbouring intersections. It reports up to 42.6 % lower EV travel time (from a secondary summary). The publisher DOI was not seen. [UNVERIFIED: 10.1016 DOI]
- Bieker-Walz and Behrisch, "Modelling green waves for emergency vehicles using connected traffic data", SUMO User Conference 2019, EPiC Series in Computing vol. 62, doi:10.29007/sj1m, https://easychair.org/publications/paper/6KGt. SUMO-based EV green wave: the EV sends its route, and signals compute the arrival time slot at each intersection on it. Page range differs between sources (10-20 vs 1-11).
- Noori, Fu, Shiravi, "Connected-vehicle-based traffic signal control strategy for emergency vehicle preemption", TRB 95th Annual Meeting, 2016, paper 16-6763, https://trid.trb.org/View/1394483. SUMO, Toronto network; uses predicted queue length to clear the queue ahead of the EV. Reported response-time cuts of about 43-51 % come from a catalog summary, not the full text.
- Bullock, Morales, Sanderson, "Evaluation of Emergency Vehicle Signal Preemption on the Route 7 Virginia Corridor", FHWA-RD-99-070, 1999, https://rosap.ntl.bts.gov/view/dot/35851. Corridor effect of preemption on coordination was minor (+1.6 % average travel time). This replaces the "Nelson and Bullock 2000, TRR 1727" citation from the first draft, which I could not find and have removed.
- Haghani, Tian, Hu, "Simulation model for real-time emergency vehicle dispatching and routing", Transportation Research Record 1882 (2004), 176-183, https://trid.trb.org/View/746522. Live-travel-time EV dispatch and routing. The abstract does not mention preemption. This replaces the unverified "Optimization model" 2003 citation.
- Xie et al., University of Melbourne, VTC 2017 (https://people.eng.unimelb.edu.au/etanin/vtc17.pdf): the EV broadcasts route info and all signals on its path are preempted. Only the search snippet was seen. [UNVERIFIED: full title and authors]
- A Penn State/Maryland/Virginia "route-based preemption with dynamic offsets" study (about 31 % EV travel-time cut, 13 % better than per-intersection preemption), https://trid.trb.org/View/1364460 and https://trid.trb.org/View/1128819. Seen only through search snippets (the TRID pages were not reachable). [UNVERIFIED: authors, titles, years]

**Search outcome on the two specific questions.** I found no paper that lowers edge weights where a signal will be green because of preemption. EMVLight and the Bieker-Walz work are the closest: they re-route on live times, and preempt separately or jointly. I also found no paper that defines control over "all signals within k hops of an EV route" with their neighbours. The nearest work is route-wide preemption (Xie et al., Bieker-Walz and Behrisch, the route-based dynamic-offset study) and EMVLight's spatially discounted neighbour agents. The bubble idea therefore looks like a gap, but my search was limited to a few queries.

**The project's observed problem.** With zero signal penalty the replanner steered the ambulance around all signals. This follows from the weights and is not a bug in the router. SUMO's edge travel times from live measurement include the queueing delay on the approach edge, and only that. A signalised arterial has queues that raise its edge times, while an unsignalised side street has none. With no explicit penalty the router still sees the arterial as slower, so it avoids signals, and the preemption controller then never gets to help. This is the classic "the measured weights already encode the signals" effect. Two ways out:
- Price the preemption in the weights: the ambulance's expected delay at a controlled signal is near zero when preemption is active. Use a penalty tied to the controller mode (regular: full expected delay; preempt/bubble: small).
- Route on free-flow time plus a small penalty, so routing ignores signal queues, and rely on the controller to clear them.

Either way the comparison between "regular", "preempt" and "bubble" is only fair if the route is the same, or if the routing penalty is consistent with each mode. This matches the coordinator note to keep both fixed-route and dynamic-routing experiment sets.

## 4. Graph neighbourhoods for control

**k-hop neighbourhoods.** The set of nodes within k edges of a node, also called a ball B(v, k). For control, a k-hop ring around a route is the union of balls around its junctions. The project's bubble is: the next 3 signalised junctions on the route plus their 1-hop neighbour signals. Note that "hop" counts edges between signalised nodes in the signal-only graph, or between any junctions in the full graph. The coordinator chose signals only. In the signal-only graph, two signals joined by a long unsignalised road are 1 hop, so the physical radius varies a lot. A metric ring (metres or seconds) can be a better complement.

**Max-pressure.** Varaiya (2013, "Max pressure control of a network of signalized intersections", Transportation Research Part C 36:177-195) proves stability for a decentralised policy using only local queue differences. It is graph-local by construction. It is the standard background controller and the baseline the bubble would be compared to. The proof of throughput optimality holds for the max-pressure policy, but adding forced phases (preemption) changes the assumptions, so stability is not guaranteed **[UNVERIFIED: whether any paper proves this for preemption]**.

**GNN / RL signal control.**
- Wei et al., PressLight (KDD 2019) links RL reward to pressure.
- Wei et al., CoLight (CIKM 2019) uses graph attention over neighbouring intersections.
- Chen et al., "Toward A Thousand Lights" (AAAI 2020) is MPLight, a decentralised RL controller for thousands of signals.

Verified: CoLight, doi:10.1145/3357384.3357902 (arXiv:1905.05717); MPLight, doi:10.1609/aaai.v34i04.5744, AAAI 34(04), pp. 3414-3421. I did not re-check PressLight. The shared idea is that each signal sees its own state plus its graph neighbours' state, the same structure as the bubble's 1-hop neighbours. These papers give a justification for the 1-hop ring (influence of a signal decays with graph distance).

**Corridor and green wave.** A green wave is a path in the graph whose signal offsets are set to the travel time along it. Preemption along an EV route creates a dynamic green wave for one vehicle. The offset of each signal should equal the ambulance's expected arrival time at it, so the lead time to switch a signal is its distance to the vehicle divided by speed, plus the phase transition time (yellow, minimum green, all-red clearance). The 3-ahead rule is a fixed lookahead in hops. A time-based lookahead (say 30-45 s of expected travel) is the more standard form in real preemption systems (Bieker-Walz and Behrisch's per-intersection time slots are an example.).

No paper found that does exactly "control all signals within k hops of a route and their neighbours" for EVs. The nearest relatives are decentralised neighbourhood controllers (above), route-wide preemption (section 3) and EMVLight.

## 5. Graph-level metrics

**Betweenness centrality.** Freeman (1977, Sociometry 40(1):35-41) defines it. Brandes (2001, J. Mathematical Sociology 25(2):163-177) gives the O(VE) algorithm for unweighted graphs, and O(VE + V^2 log V) for weighted ones. Use weights = free-flow travel time. High-betweenness junctions carry many shortest paths. Signals there matter most for any route, and they are where a preemption failure or a long queue hurts most. Plan: compute edge and node betweenness with OSMnx/NetworkX, then check whether the signals the bubble hits most often are high-betweenness ones. NetworkX has `betweenness_centrality(weight=...)`.

**Macroscopic fundamental diagram (MFD).** Geroliminis and Daganzo (2008, Transportation Research Part B 42(9):759-770, "Existence of urban-scale macroscopic fundamental diagrams: Some experimental findings") show a regional relation between accumulation (vehicles in the region) and trip completion rate. It gives a network-wide congestion level on one curve. For the thesis: record vehicles in network vs. flow in SUMO for each background demand level, and report ambulance travel time against accumulation. This ties results to a congestion measure and not just to "low/medium/high demand". Caveat: a stable MFD needs fairly homogeneous congestion, and Skopje's has not been checked. **[UNVERIFIED]**

**Connectivity.** Check:
- Strongly connected component (so every origin/destination pair has a directed path; SUMO networks from OSM often have dead-end fragments).
- Node degree distribution, and number of signalised nodes.
- Mean shortest-path length in hops and in seconds.

Bridges and river crossings matter. Skopje is split by the Vardar. Few crossings means high betweenness there and fewer alternative routes, so route choice is more limited than in a grid. I did not verify the number of crossings in the data. Count them from `skopje.osm`.

## Key references

| # | Citation | What it gives the thesis |
|---|----------|--------------------------|
| 1 | Dijkstra 1959, Numer. Math. 1:269-271 | Baseline shortest path |
| 2 | Hart, Nilsson, Raphael 1968, IEEE TSSC 4(2):100-107 | A*, admissible heuristic condition |
| 3 | Geisberger et al. 2008, WEA, LNCS 5038:319-333 | Contraction hierarchies, why static preprocessing breaks on live weights |
| 4 | Bast et al. 2016, arXiv:1504.05140 | Survey of route planning, context |
| 5 | Cooke and Halsey 1966, J. Math. Anal. Appl. 14(3):493-498 | Time-dependent shortest path origin |
| 6 | Dreyfus 1969, Oper. Res. 17(3):395-412 | Dijkstra valid under FIFO |
| 7 | Orda and Rom 1990, JACM 37(3):607-625, doi:10.1145/79147.214078 | Non-FIFO and waiting cases |
| 8 | Peeta and Ziliaskopoulos 2001, Netw. Spat. Econ. 1:233-265 | Dynamic assignment, rerouting oscillation |
| 9 | Winter 2002, GeoInformatica 6(4):345-361, doi:10.1023/A:1020853410145 | Turn costs in routing |
| 10 | Lopez et al. 2018, IEEE ITSC | SUMO network and simulation model |
| 11 | Varaiya 2013, Transp. Res. C 36:177-195 | Max-pressure baseline controller |
| 12 | Wei et al. 2019, CoLight, CIKM, doi:10.1145/3357384.3357902 | Neighbour-aware signal control |
| 13 | Chen et al. 2020, MPLight, AAAI 34(04):3414-3421, doi:10.1609/aaai.v34i04.5744 | Decentralised large-scale control |
| 14 | Su et al. 2023, EMVLight, Transp. Res. C 146:103955, arXiv:2206.13441; Bieker-Walz and Behrisch 2019, doi:10.29007/sj1m | Joint EV routing and preemption; SUMO green wave |
| 15 | Freeman 1977, Sociometry 40(1):35-41; Brandes 2001, J. Math. Sociol. 25(2):163-177 | Betweenness definition and algorithm |
| 16 | Geroliminis and Daganzo 2008, Transp. Res. B 42(9):759-770 | MFD, congestion level |
| 17 | Boeing 2017, Comput. Environ. Urban Syst. 65:126-139 | OSMnx, graph metrics on the OSM network |
| 18 | Porta, Crucitti, Latora 2006, Environ. Plann. B 33(5):705-725, arXiv:physics/0506009 | Primal street-network analysis |

## How this maps to the project

- **Zero penalty sends the ambulance around signals.** Measured edge times already contain signal queues, so signalised arterials look slow. Tie the routing penalty to the controller mode, or route on free-flow time, and state the choice in the thesis. Keep the fixed-route set as the clean comparison.
- **Route oscillation.** The 30 s replan can flip between two near-equal routes. Add hysteresis (switch only if gain exceeds a threshold) and log the number of route switches per run as a metric.
- **Non-FIFO and stale weights.** A snapshot of live weights is not time-dependent routing. For long routes the far edges are stale. Mention it as a limitation, and keep the replan period short enough to compensate.
- **A\* admissibility.** If preemption lowers edge times below distance/vmax, the heuristic can overestimate. Use Dijkstra, or compute the heuristic from the lowest possible edge time.
- **Bubble hop definition.** "3 signals deep" in the signal-only graph has a variable physical radius. Report the average metres and seconds covered, and consider a time-based lookahead as a further experiment.
- **Which signals matter.** Compute betweenness on the Skopje graph and compare it with the signals the bubble touches. This explains where the preemption benefit and the cross-traffic cost concentrate.
- **Congestion axis.** Use MFD accumulation (vehicles in the network) as the x-axis for results, in addition to the demand level.
- **Literature gap.** A web search found no paper on controlling the k-hop ring around an EV route. Do a proper search before claiming novelty, and record which parts are [UNVERIFIED] here.
