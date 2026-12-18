# Discrete systems theory for ambulance preemption in SUMO

Scope: DES / discrete-time theory applied to road traffic and signal control.
Verification note: the first draft was from memory; on 2026-12-18 most references were checked against Crossref (api.crossref.org/works/<DOI>) and publisher/repository pages. Items marked [VERIFIED-CROSSREF] or with a source URL were confirmed; items still marked [UNVERIFIED] could not be checked (Crossref rate-limited some lookups).

## 1. Discrete-event systems foundations

- A DES has a discrete state space and is driven by the occurrence of asynchronous events. State changes happen at event instants; between events nothing changes. Cassandras & Lafortune build the theory in layers: languages and automata (logical level), timed automata and Petri nets (timed level), stochastic timed automata, generalized semi-Markov processes and discrete-event simulation (stochastic level).
  - Cassandras, C. G., Lafortune, S., *Introduction to Discrete Event Systems*, 2nd ed., Springer, 2008. DOI 10.1007/978-0-387-68612-7 (https://doi.org/10.1007/978-0-387-68612-7). Verified in Crossref (title, authors, publisher, year).
- Time-driven vs event-driven: a time-driven simulator advances the clock by a fixed step and updates all state at every tick. An event-driven simulator keeps an event list and jumps to the next event time. SUMO is time-driven (step 1 s here), but the quantities that matter for control (phase switch, ambulance enters or leaves an edge, queue empties) behave as events that are detected at tick resolution. Cassandras & Lafortune ch. 1 and the simulation chapters cover this distinction. Zeigler's DEVS formalism gives a formal route to treat a time-stepped model as a special case of DES.
  - Zeigler, B. P., Praehofer, H., Kim, T. G., *Theory of Modeling and Simulation*, 2nd ed., Academic Press, 2000.
- Supervisory control: a plant (the logical DES) is restricted by a supervisor that disables controllable events so that the closed loop stays in a legal language. Signal preemption is a natural example: "grant green to the ambulance approach" is a controllable event that the supervisor enables or disables.
  - Ramadge, P. J., Wonham, W. M., "The control of discrete event systems", *Proc. IEEE* 77(1):81-98, 1989. DOI 10.1109/5.21072 [VERIFIED-CROSSREF].
- Hybrid systems: continuous vehicle dynamics (speed, position) combined with discrete mode switches (signal phase). Hybrid automata are the standard formalism. SUMO is a discretised hybrid system, with Krauss-type speed updates in the continuous part and phase indices in the discrete part.
  - Henzinger, T. A., "The theory of hybrid automata", *Proc. 11th IEEE LICS*, 1996, pp. 278-292. DOI 10.1109/LICS.1996.561342 [UNVERIFIED: Crossref lookup failed].
  - Alur, R., Dill, D. L., "A theory of timed automata", *Theor. Comput. Sci.* 126(2):183-235, 1994. DOI 10.1016/0304-3975(94)90010-8 [VERIFIED-CROSSREF].

## 2. DES models of signalized traffic

- Petri nets. Places and transitions model phases, vehicle queues and the controller state. Timed and hybrid Petri nets are widely used for intersections and arterials.
  - Murata, T., "Petri nets: properties, analysis and applications", *Proc. IEEE* 77(4):541-580, 1989. DOI 10.1109/5.24143 [VERIFIED-CROSSREF]. Use as the Petri net background citation.
  - Di Febbraro, A., Giglio, D., Sacco, N., "Urban traffic control structure based on hybrid Petri nets", *IEEE Trans. Intell. Transp. Syst.* 5(4):224-237, Dec 2004. DOI 10.1109/TITS.2004.838180 (record: https://iris.unige.it/handle/11567/248824). Verified via search records. The abstract says the hybrid Petri net model is used to coordinate several traffic lights to improve service for public and emergency vehicles, with the vehicle flow time-driven and the signal logic discrete-event; validated on Turin data.
  - Emergency-vehicle preemption with Petri nets (found and verified):
    - Huang, Y.-S., Weng, Y.-S., Zhou, M., "Design of traffic safety control systems for emergency vehicle preemption using timed Petri nets", *IEEE Trans. Intell. Transp. Syst.* 16(4):2113-2120, 2015. DOI 10.1109/TITS.2015.2395419 (https://digitalcommons.njit.edu/fac_pubs/6867). Timed Petri net model of an intersection, liveness and reversibility checks, and a new preemption policy that also lets queued vehicles in the EV direction discharge. Discrete event system is a listed keyword. Closest prior work to this thesis in method.
    - Mu, H., Liu, L., Li, X., "Signal preemption control of emergency vehicles based on timed colored Petri nets", *Discrete Dyn. Nat. Soc.* 2018, Article ID 7095485. DOI 10.1155/2018/7095485 (https://ideas.repec.org/a/hin/jnddns/7095485.html). Urban network model with monitoring, phase-time determination and phase-switching subsystems; simulation shows safe EV passage with limited disturbance to other traffic.
- Max-plus algebra. Systems where an event waits for the latest of several predecessors (a signal turns green after both the minimum green and the clearance time) are linear in the (max,+) semiring. This gives analytic cycle-time and synchronisation results for signal networks and coordinated arterials.
  - Baccelli, F., Cohen, G., Olsder, G. J., Quadrat, J.-P., *Synchronization and Linearity*, Wiley, 1992.
  - Heidergott, B., Olsder, G. J., van der Woude, J., *Max Plus at Work*, Princeton University Press, 2006 (contains a railway and traffic-flavoured treatment).
  - De Schutter, B., van den Boom, T., "Model predictive control for max-plus-linear discrete event systems", *Automatica* 37(7):1049-1056, 2001. DOI 10.1016/S0005-1098(01)00054-1 [VERIFIED-CROSSREF]. This is MPC on a DES, which fits the thesis framing.
- Timed automata and supervisory control of signals: a search found no paper applying timed automata or supervisory-control synthesis (Ramadge-Wonham) specifically to emergency-vehicle signal priority; this looks like a gap. Adjacent work: Olveczky and Meseguer, a formal specification and verification study of a distributed four-way intersection controller that detects nearby emergency vehicles and switches to an emergency regime (arXiv 1009.4265, https://arxiv.org/abs/1009.4265; authors/title as reported by search, [UNVERIFIED] until opened); Kamput et al., scalable UPPAAL templates for traffic-light systems, *IEEE Access*, 2024 [UNVERIFIED details; doc listed at https://doaj.org/article/2126f3b27b784344b23b2633f3143c46]. The conflict-free phase logic of SUMO's traffic-light programs is itself a finite automaton with timed transitions.
- Surveys placing these methods in context:
  - Papageorgiou, M., Diakaki, C., Dinopoulou, V., Kotsialos, A., Wang, Y., "Review of road traffic control strategies", *Proc. IEEE* 91(12):2043-2067, 2003. DOI 10.1109/JPROC.2003.819610 [VERIFIED-CROSSREF; Crossref lists a typo "Kiakaki" for Diakaki].
  - Wei, H., Zheng, G., Gayah, V., Li, Z., "A survey on traffic signal control methods", arXiv:1904.08117, 2019.

## 3. Discrete traffic flow models

- Cellular automata: road = lattice of cells, one vehicle per cell, parallel update with integer positions and speeds. The Nagel-Schreckenberg model has four rules: accelerate, brake to gap, random slowdown with probability p, move. It is discrete in space, time and state.
  - Nagel, K., Schreckenberg, M., "A cellular automaton model for freeway traffic", *J. Physique I* 2(12):2221-2229, 1992. DOI 10.1051/jp1:1992277 [VERIFIED-CROSSREF].
- Cell transmission model (CTM): a discretisation of the Lighthill-Whitham-Richards kinematic wave model. Road is split into cells, flow between cells is min(sending, receiving), time step equals cell length over free-flow speed. A discrete-time dynamic system on a graph, well suited to signal control formulations.
  - Daganzo, C. F., "The cell transmission model: a dynamic representation of highway traffic consistent with the hydrodynamic theory", *Transp. Res. B* 28(4):269-287, 1994. DOI 10.1016/0191-2615(94)90002-7 [VERIFIED-CROSSREF]. Part II (network traffic): *Transp. Res. B* 29(2):79-93, 1995 [UNVERIFIED].
- Store-and-forward (SaF): each link has a queue, discrete-time update x(k+1) = x(k) + T(inflow - outflow), outflow limited by green time times saturation flow. The classic aggregate model for network-wide signal control, solved by LQ or QP.
  - Aboudolas, K., Papageorgiou, M., Kosmatopoulos, E., "Store-and-forward based methods for the signal control problem in large-scale congested urban road networks", *Transp. Res. C* 17(2):163-174, 2009. DOI 10.1016/j.trc.2008.10.002 [VERIFIED-CROSSREF].
- Queueing-network view: an intersection is a set of queues served by a signal-gated server (a polling system); a network of intersections is a queueing network. Max-pressure is analysed in exactly this framework. Cassandras & Lafortune cover queueing models of DES.
- Microscopic car-following in discrete time: SUMO's default model is Krauss, a safe-speed model with a driver imperfection term (sigma) and reaction time tau, updated each step.
  - Krauss, S., Wagner, P., Gawron, C., "Metastable states in a microscopic model of traffic flow", *Phys. Rev. E* 55(5):5597-5602, 1997. DOI 10.1103/PhysRevE.55.5597 [VERIFIED-CROSSREF].
  - Alvarez Lopez, P., Behrisch, M., Bieker-Walz, L., Erdmann, J., Flotterod, Y.-P., Hilbrich, R., Lucken, L., Rummel, J., Wagner, P., Wiessner, E., "Microscopic traffic simulation using SUMO", *Proc. 21st IEEE ITSC*, Maui, 2018, pp. 2575-2582. DOI 10.1109/ITSC.2018.8569938 [VERIFIED-CROSSREF; first author is Pablo Alvarez Lopez, author order in Crossref differs from the draft].
  - Krauss' PhD thesis (DLR, 1998), "Microscopic modeling of traffic flow: investigation of collision free vehicle dynamics", is the original derivation. [UNVERIFIED: exact report number.]
  - Check the SUMO documentation page for the Krauss model and for the lane-change and sub-lane models for the ambulance behaviour (siren, moving aside). That is documentation, cite as "SUMO documentation, accessed <date>".

## 4. Discrete-time control of signals

- Max-pressure (backpressure): at each decision step the controller activates the phase with the largest "pressure", the sum over its movements of (upstream queue minus downstream queue) times saturation rate. Needs only local queue counts of the intersection and its neighbours (graph edges), no demand model. Varaiya proves throughput-optimality (queue stability whenever any stabilising policy exists) under a store-and-forward model with unlimited storage.
  - Varaiya, P., "Max pressure control of a network of signalized intersections", *Transp. Res. C* 36:177-195, 2013. DOI 10.1016/j.trc.2013.08.014 [VERIFIED-CROSSREF].
  - Tassiulas, L., Ephremides, A., "Stability properties of constrained queueing systems and scheduling policies for maximum throughput in multihop radio networks", *IEEE Trans. Autom. Control* 37(12):1936-1948, 1992. DOI 10.1109/9.182479 [VERIFIED-CROSSREF]. Origin of backpressure.
  - Relevance: the "bubble" controller looks at neighbouring signals via the graph, which is the same information pattern as max-pressure. Max-pressure maximises throughput, bubble minimises ambulance delay, so they differ in objective, not in structure.
- Model predictive control: predict queues over a horizon with SaF or CTM, optimise green splits, apply the first step, repeat (receding horizon). The ambulance bubble with ETA vs clearance-time check is a one-shot predictive rule, a simplified MPC with horizon = ambulance travel time.
  - Lin, S., De Schutter, B., Xi, Y., Hellendoorn, H., "Fast model predictive control for urban road networks via MILP", *IEEE Trans. Intell. Transp. Syst.* 12(3):846-856, 2011. DOI 10.1109/TITS.2011.2114652 [VERIFIED-CROSSREF].
- Queue-based actuation: actuated controllers extend or terminate phases from detector calls (gap-out, max-out). SUMO's own "actuated" and "delay_based" programs are of this type. Cite SUMO documentation.
- Emergency vehicle priority as a control problem: published work covers (a) preemption (immediate phase change on detection), (b) conditional priority via optimisation of the upcoming signals, (c) route optimisation. I could not recall specific papers with enough certainty to list them. [UNVERIFIED] Other agents in this research set cover the emergency-vehicle literature. Here the contribution is the framing: preemption is a controllable-event problem, with a disturbance (queue) that must be cleared before the ambulance arrives.

## 5. Replications, seeds, statistical testing

- A stochastic simulation run is one sample path. Output of a single run cannot support a claim; one needs independent replications (different seeds), confidence intervals on the mean of a per-run statistic (e.g. ambulance travel time), and the replication count chosen from a target half-width. Law covers terminating simulations (the ambulance trip ends when the ambulance arrives, so replication/deletion is the right method, no steady-state warm-up analysis per se, but a warm-up so the network is loaded before dispatch).
  - Law, A. M., *Simulation Modeling and Analysis*, 5th ed., McGraw-Hill, 2015 (earlier editions Law & Kelton, 2000). Chapters on output analysis for terminating simulations, comparing alternatives, variance reduction.
  - Banks, J., Carson, J. S., Nelson, B. L., Nicol, D. M., *Discrete-Event System Simulation*, 5th ed., Pearson, 2010.
- Comparing alternatives: use the same seeds across controllers (common random numbers, CRN) so differences are paired. Compute the per-seed difference, then a confidence interval or paired t-test (or Wilcoxon signed-rank if differences are non-normal) on the differences. CRN reduces the variance of the difference when outputs under the two systems are positively correlated.
  - Glasserman, P., Yao, D. D., "Some guidelines and guarantees for common random numbers", *Management Science* 38(6):884-908, 1992. DOI 10.1287/mnsc.38.6.884 [VERIFIED-CROSSREF].
  - Caveat: in SUMO, CRN holds only partly. If the controller changes which vehicles interact with the ambulance, the random draws (departure jitter, driver sigma) are consumed in the same order only while vehicle insertion and the number of RNG calls are unchanged. The ambulance should not change the traffic demand file. This must be tested, not assumed. [Check in SUMO docs how --seed relates to --random and to per-vehicle RNG.]
- Multiple comparisons: with three controllers plus the distance sweep, state the number of tests and correct (Bonferroni or Holm), or report effect size with CIs and do not rely on p-values.

Books not looked up online (Baccelli et al. 1992, Heidergott et al. 2006, Zeigler et al. 2000, Law 2015, Banks et al. 2010) are standard texts; edition and publisher are from memory and must be confirmed against the library record. Law & Kelton and Law editions exist; use the edition actually consulted.

## References table

| # | Citation | Gives the thesis |
|---|---|---|
| 1 | Cassandras, Lafortune, *Intro. to Discrete Event Systems*, Springer 2008 | Definitions of state, event, time- vs event-driven; base chapter for the framing |
| 2 | Ramadge, Wonham, Proc. IEEE 1989 | Supervisory control: preemption as enabling/disabling controllable events |
| 3 | Henzinger, LICS 1996 | Hybrid automata: continuous vehicle motion plus discrete phases |
| 4 | Alur, Dill, TCS 1994 | Timed automata: formal model of signal phase timers |
| 5 | Murata, Proc. IEEE 1989 | Petri net background for intersection models |
| 6 | Baccelli et al., *Synchronization and Linearity*, 1992 | Max-plus algebra for timed event networks |
| 7 | De Schutter, van den Boom, Automatica 2001 | MPC on a DES (max-plus) |
| 8 | Nagel, Schreckenberg, J. Physique I 1992 | Cellular-automaton traffic: discrete space, time, state |
| 9 | Daganzo, Transp. Res. B 1994 (and 1995) | Cell transmission model: discrete-time flow on a graph |
| 10 | Aboudolas et al., Transp. Res. C 2009 | Store-and-forward model for network signal control |
| 11 | Krauss, Wagner, Gawron, Phys. Rev. E 1997 | The car-following model SUMO runs each step |
| 12 | Lopez et al., IEEE ITSC 2018 | The citation for SUMO itself; step size, TraCI |
| 13 | Varaiya, Transp. Res. C 2013 | Max-pressure: graph-neighbour information, stability proof, contrast with bubble |
| 14 | Tassiulas, Ephremides, IEEE TAC 1992 | Origin of backpressure |
| 15 | Lin et al., IEEE T-ITS 2011 | MPC for urban networks: horizon/predictive framing for bubble |
| 16 | Papageorgiou et al., Proc. IEEE 2003 | Survey of signal-control strategies, taxonomy |
| 17 | Law, *Simulation Modeling and Analysis*, 5th ed., 2015 | Replications, CIs, comparing alternatives |
| 18 | Glasserman, Yao, Mgmt Sci 1992 | Justification of common random numbers |
| 19 | Huang, Weng, Zhou, IEEE T-ITS 2015 (DOI 10.1109/TITS.2015.2395419) | Timed Petri net DES model of EV preemption: closest prior work |
| 20 | Mu, Liu, Li, Discrete Dyn. Nat. Soc. 2018 (DOI 10.1155/2018/7095485) | Timed colored Petri net EV preemption on a network |
| 21 | Di Febbraro, Giglio, Sacco, IEEE T-ITS 2004 (DOI 10.1109/TITS.2004.838180) | Hybrid Petri net signal network, includes EV service |

## How to frame the thesis

- State the system class up front: a stochastic, time-driven discrete system (SUMO step = 1 s, Krauss car-following updated per step) on a weighted directed graph (edges = road segments weighted by length or travel time, nodes = junctions, a subset signalised). Cite Cassandras & Lafortune, Lopez et al., Krauss et al.
- Events: signal phase change, ambulance enters/leaves an edge, ambulance reaches distance d from a signal, queue empties, and the ambulance arrival. Observed at tick resolution, so the event times are quantised to 1 s. State this as a measurement-resolution limit.
- Hybrid view: vehicle kinematics are the continuous part, signal phase is the discrete mode; the controller only acts on the discrete mode through TraCI at each step (sample-and-hold feedback).
- Controller 1 (siren only): open loop, the signals ignore the ambulance, only vehicle behaviour changes (yield and passing). It is the baseline plant without supervisory control.
- Controller 2 (fixed preemption at d): an event-triggered feedback rule, guard "distance to signal <= d" fires the controllable event "set green on the ambulance approach". d is a design parameter swept 50-500 m, so the analysis is a parameter sweep of a single threshold. Trade-off: too small d leaves queues uncleared, too large d wastes green on cross traffic.
- Controller 3 (dynamic bubble): a predictive, graph-based feedback rule. It takes the next 3 signals on the route plus their graph neighbours and fires when the queue-clearance time exceeds the ambulance ETA. It resembles a one-shot MPC with horizon = ETA, and shares the neighbour-information pattern of max-pressure (Varaiya). State that it lacks a stability proof, and that max-pressure targets throughput while the bubble targets one vehicle's delay.
- Experimental design: seeds are independent replications, the same seed set is used for all three controllers (common random numbers), and results are paired differences with confidence intervals (Law; Glasserman & Yao). The run is a terminating simulation, so no steady-state analysis. Verify CRN actually holds in SUMO and report that check.
- Threats and limits: 1 s step quantises event times; the ambulance changes other vehicles' random draws, so CRN is partial; Skopje demand is synthetic or calibrated only roughly; no stability or optimality claim for the bubble, only empirical comparison.
