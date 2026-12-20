"""TraCI controller: runs SUMO, replans the ambulance route live, handles signals.

Normally started by scenario.py; run it directly only with hand-made route files.
"""

import argparse
import copy
import json
import math
import os
from pathlib import Path
import time
import traci
import sumolib
import networkx as nx
from route_pdf import write_route_pdf
from search_defaults import (
    load_search_defaults, non_negative_float, positive_float,
)
from scenario import AMBULANCE_SPEED_FACTOR  # 115% of the speed limit
from smart_city import EdgeTrafficMetric, collect_smart_city_metrics
from legacy_bubble import LegacyBubble
from bubble2 import Bubble2
from bubble3 import Bubble3
from bubble4 import Bubble4
from clearance import Clearance
from teleports import TeleportLog
from bubble import (MAX_PRESENCE, YELLOW, DynamicBubble, Stall, dynamic_distance, predicted_seconds,
                    yellow_state, D_MIN, D_MAX, V_FRACTION)

# ---------- settings you may want to change ----------
AMB = "amb0"                      # vehicle ID of the ambulance in the route files
PREEMPT_GREEN_SECONDS = 5         # [s] how long a requested green is held
SMART_CITY_SAMPLE_INTERVAL = 30.0  # [s] heat-map sampling (never below the replan interval)
AUTO_TLS_PENALTY_NO_PREEMPT = 15  # [s] automatic traffic-light penalty without priority
GUI_SLOWDOWN_SLEEP = 0.1          # [s] wall-clock pause per step once the ambulance is in
QUEUE_REPORT_EVERY = 10           # [s] print the queue ahead of a stopped ambulance

# GUI runs use normal signal cycles by default; --preempt opts in to ambulance priority.
search_defaults = load_search_defaults()
parser = argparse.ArgumentParser(
    description="Run the ambulance SUMO simulation."
)
parser.add_argument("--gui", action="store_true")
signal_group = parser.add_mutually_exclusive_group()
signal_group.add_argument("--preempt", action="store_true")
signal_group.add_argument("--no-preempt", action="store_true")
parser.add_argument("--sumo-route", action="store_true")
parser.add_argument("--passenger-routes")
parser.add_argument("--ambulance-route", default="amb.rou.xml")
parser.add_argument("--config-file", default="run.sumocfg")
parser.add_argument("--network-file", default="net.net.xml")
parser.add_argument("--tripinfo-output")
parser.add_argument("--preempt-distance", type=lambda s: s if s == "dynamic" else float(s), default=120,
                    help="fixed preemption: request green when a signal is this close [m], or "
                         "'dynamic' (PD arm, docs/PD-SPEC.md)")
parser.add_argument("--pd-min", type=float, default=D_MIN, help="PD: smallest distance [m]")
parser.add_argument("--pd-max", type=float, default=D_MAX, help="PD: largest distance [m]")
parser.add_argument("--pd-speed-fraction", type=float, default=V_FRACTION,
                    help="PD: v = max(speed, this * lane speed limit)")
parser.add_argument("--route-pdf", default="ambulance-route.pdf")
parser.add_argument("--map-name")
parser.add_argument(
    "--search-algorithm",
    choices=("dijkstra", "astar"),
    default=search_defaults.search_algorithm,
)
parser.add_argument(
    "--replan-interval", type=positive_float,
    default=search_defaults.replan_interval)
parser.add_argument(
    "--traffic-light-penalty", type=non_negative_float,
    default=search_defaults.traffic_light_penalty,
)
parser.add_argument(
    "--astar-heuristic-weight", type=non_negative_float,
    default=search_defaults.astar_heuristic_weight,
)
parser.add_argument(
    "--force-cycle", action="store_true",
    help="without priority, rewrite every signal to the green+red cycle",
)
parser.add_argument(
    "--ambulance-model", choices=("bluelight", "plain"), default="bluelight",
    help="bluelight turns on SUMO's sublane model so other cars form a rescue lane",
)
parser.add_argument(
    "--controller", choices=("fixed", "bubble", "legacy", "bubble2", "bubble3", "bubble4"), default="fixed",
    help="signal priority: fixed = green within 120 m of the next signal; bubble = "
         "proactively clear the next 3 route junctions and their neighbours",
)
parser.add_argument("--bubble-lookahead", type=int, default=3,
                    help="bubble: signals on the route to clear ahead (default: 3)")
parser.add_argument("--bubble-depth", type=int, default=1,
                    help="bubble: neighbour rings around those junctions (default: 1)")
parser.add_argument("--bubble3-fixes", default="",
                    help="bubble3: letters of the fixes to enable, any subset of LSRTEQ (docs/BUBBLE3-SPEC.md)")
parser.add_argument("--clearance", action="store_true",
                    help="safe switching in every preempting arm: min green, yellow, all-red, min hold "
                         "(docs/BUBBLE4-SPEC.md); default off = the old switching")
parser.add_argument("--route-cost", choices=("live", "bubble"), default="live",
                    help="own route: live = cars' travel time now; bubble = on roads that end at a "
                         "signal, the time the bubble predicts for the ambulance")
parser.add_argument("--car-rerouting", type=float, default=0,
                    help="cars re-route around jams every N s (0 = fixed routes)")
parser.add_argument("--car-routing-algorithm", choices=("dijkstra", "astar", "CH", "CHWrapper"), default="dijkstra",
                    help="SUMO router of the cars' rerouting devices (astar avoids a SUMO 1.28/1.29 crash)")
parser.add_argument("--stop-after-arrival", type=float, default=-1,
                    help="end the run this many s after the ambulance arrives (-1 = run to --end-time)")
parser.add_argument("--scenario-parameters", type=json.loads, default={})
parser.add_argument("--end-time", type=float)
parser.add_argument(
    "--green-seconds", type=positive_float, default=25,
    help="green/red cycle setting; combined with --red-seconds (default: 25)",
)
parser.add_argument(
    "--red-seconds", type=positive_float, default=25,
    help="red/green cycle setting; combined with --green-seconds (default: 25)",
)
options = parser.parse_args()

if not isinstance(options.scenario_parameters, dict):
    parser.error("--scenario-parameters must be a JSON object")

GUI = options.gui
PREEMPT = options.preempt or not options.no_preempt and not GUI
OWN_ROUTE = not options.sumo_route
if options.route_cost == "bubble" and not (PREEMPT and OWN_ROUTE and options.controller == "bubble"):
    parser.error("--route-cost bubble needs --preempt --controller bubble and its own route")
if options.clearance and not (PREEMPT and options.controller != "legacy"):
    parser.error("--clearance needs --preempt and a controller other than legacy")
CLEAR = Clearance() if options.clearance else None
REPLAN = options.replan_interval
PREEMPT_DISTANCE = options.preempt_distance  # [m] fixed preemption trigger, or "dynamic" (PD)
PD = PREEMPT_DISTANCE == "dynamic"
SIGNAL_EVENTS: list[tuple] = []  # (time, tls, controller, event, seconds) -> signals.csv
# [s] kazna za semafor na kraj od ulica
TLS_PENALTY = (
    options.traffic_light_penalty
    if options.traffic_light_penalty is not None
    else 0 if PREEMPT else AUTO_TLS_PENALTY_NO_PREEMPT
)
GREEN_SECONDS = options.green_seconds
RED_SECONDS = options.red_seconds
SEARCH_ALGORITHM = options.search_algorithm
ASTAR_HEURISTIC_WEIGHT = options.astar_heuristic_weight

tag = ("own" if OWN_ROUTE else "sumo") + \
    ("_preempt" if PREEMPT else "_nopreempt")
args = ["-c", options.config_file, "--no-step-log",
        "--tripinfo-output", options.tripinfo_output or f"tripinfo_{tag}.xml",
        # A crash must not teleport the ambulance ahead for free.
        "--collision.action", "warn",
        "--tripinfo-output.write-unfinished"]
# Raw data for later analysis, next to tripinfo.xml (only when the caller names that file).
DATA_DIR = os.path.dirname(os.path.abspath(options.tripinfo_output)) if options.tripinfo_output else None
if DATA_DIR:
    args += ["--summary-output", os.path.join(DATA_DIR, "summary.xml"),        # network per second
             "--statistic-output", os.path.join(DATA_DIR, "stats.xml"),       # totals, teleports
             "--fcd-output", os.path.join(DATA_DIR, "amb_fcd.xml"),          # ambulance trace
             "--device.fcd.explicit", AMB]
    if "additional-files" not in open(options.config_file).read():
        edgedata = os.path.join(DATA_DIR, "edgedata.add.xml")
        with open(edgedata, "w") as f:  # per-road speed/occupancy, 5-minute bins
            f.write('<additional><edgeData id="ed" period="300" file="edgedata.xml"/></additional>\n')
        args += ["--additional-files", edgedata]
if options.ambulance_model == "bluelight":
    args += ["--lateral-resolution", "0.8",  # rescue lane needs the sublane model
             # React from SUMO's default 25 m: in-car siren audibility is ~30 m with AC/radio on
             # (docs/research/real-world.md s.8). 150 m made SUMO 1.28 crash in ~40% of runs
             # (docs/research/crash-investigation.md). Squeeze to half the usual gap to free room.
             "--device.bluelight.reactiondist", "25",
             "--device.bluelight.mingapfactor", "0.5"]
if options.passenger_routes:
    args += [
        "--route-files",
        f"{options.passenger_routes},{options.ambulance_route}",
    ]
if options.car_rerouting > 0:
    # Drivers avoid jams (like a navigation app); without this, fixed routes gridlock big maps.
    args += ["--device.rerouting.probability", "1",
             "--device.rerouting.period", f"{options.car_rerouting:g}",
             "--routing-algorithm", options.car_routing_algorithm]
if options.end_time is not None:
    args += ["--end", str(options.end_time)]
if GUI:
    args += ["--start", "--delay", "0"]
# Test hook (crash hunting): SUMO_OVERRIDE="--opt value ..." replaces those options' values or adds them.
_override = os.environ.get("SUMO_OVERRIDE", "").split()
for _key, _value in zip(_override[::2], _override[1::2]):
    if _key in args:
        args[args.index(_key) + 1] = _value
    else:
        args += [_key, _value]
traci.start(["sumo-gui" if GUI else "sumo"] + args)

net = sumolib.net.readNet(options.network_file)
EDGES = {edge.getID(): edge for edge in net.getEdges()
         if edge.allows("emergency")}
ENDS_AT_SIGNAL = {eid for eid, edge in EDGES.items()
                  if edge.getToNode().getType() == "traffic_light"}
MAP_NAME = options.map_name or Path.cwd().name.title() or "City network"
MAX_AMBULANCE_SPEED = max(
    (
        lane.getSpeed() * AMBULANCE_SPEED_FACTOR
        for edge in EDGES.values()
        for lane in edge.getLanes()
    ),
    default=0.0,
)


# The routing graph uses road edges as nodes. A graph link means SUMO allows
# the ambulance to drive directly from one road edge to the next. The layout
# never changes, so it is built once; costs are read live during each search.
ROUTING_GRAPH = nx.DiGraph()
for eid, edge in EDGES.items():
    ROUTING_GRAPH.add_node(eid)
    for outgoing in edge.getOutgoing():
        if outgoing.getID() in EDGES:
            ROUTING_GRAPH.add_edge(eid, outgoing.getID())


def live_edge_costs():
    """Return cost(eid): current travel time in seconds, plus TLS_PENALTY when
    the road ends at a signal. Each road is asked from SUMO at most once per
    replan, and only if the search reaches it."""
    costs = {}

    def cost(eid):
        if eid not in costs:
            if options.route_cost == "bubble" and eid in ENDS_AT_SIGNAL:
                edge = EDGES[eid]
                costs[eid] = predicted_seconds(edge.getLength() / edge.getSpeed(),
                                               max(traci.lane.getLastStepHaltingNumber(lane.getID())
                                                   for lane in edge.getLanes()),  # longest lane, as the bubble
                                               options.bubble_lookahead)
            else:
                costs[eid] = traci.edge.getTraveltime(eid) + (
                    TLS_PENALTY if eid in ENDS_AT_SIGNAL else 0)
        return costs[eid]
    return cost


def plan(cost, src, dst, algorithm):
    """Find the least-cost sequence of emergency-accessible road edges.
    Driving from road u to road v costs the time spent on road u."""
    def arc_weight(u, _v, _data):
        return cost(u)

    if algorithm == "dijkstra":
        return nx.shortest_path(
            ROUTING_GRAPH, src, dst, weight=arc_weight, method="dijkstra"
        )
    if MAX_AMBULANCE_SPEED <= 0:
        raise RuntimeError("A* requires a positive emergency-road speed limit.")

    def heuristic(edge_id, destination_id):
        source = EDGES[edge_id].getToNode().getCoord()
        destination = EDGES[destination_id].getFromNode().getCoord()
        distance = math.hypot(
            source[0] - destination[0],
            source[1] - destination[1],
        )
        return (
            distance / MAX_AMBULANCE_SPEED * ASTAR_HEURISTIC_WEIGHT
        )

    return nx.astar_path(
        ROUTING_GRAPH, src, dst, heuristic=heuristic, weight=arc_weight
    )


def set_normal_signal_cycles(green_seconds, red_seconds):
    """Fit the requested green/red cycle while preserving yellow clearances."""
    cycle_seconds = green_seconds + red_seconds
    for tls in traci.trafficlight.getIDList():
        program = traci.trafficlight.getProgram(tls)
        logic = next(
            (item for item in traci.trafficlight.getAllProgramLogics(tls)
             if item.programID == program),
            None,
        )
        if logic is None:
            raise RuntimeError(f"No active signal program found for {tls}")

        green_phase_indices = [
            index for index, phase in enumerate(logic.phases)
            if any(state in "Gg" for state in phase.state)
            and not any(state in "yY" for state in phase.state)
        ]
        green_duration = sum(
            logic.phases[index].duration for index in green_phase_indices)
        fixed_duration = sum(
            phase.duration for index, phase in enumerate(logic.phases)
            if index not in green_phase_indices
        )
        target_green_duration = cycle_seconds - fixed_duration
        if (green_seconds <= 0 or red_seconds <= 0 or not green_phase_indices
                or green_duration <= 0 or target_green_duration <= 0):
            raise RuntimeError(
                f"Cannot fit the requested cycle into the signal program for {tls}")

        updated_logic = copy.deepcopy(logic)
        scale = target_green_duration / green_duration
        for index in green_phase_indices:
            updated_logic.phases[index].duration *= scale
        traci.trafficlight.setProgramLogic(tls, updated_logic)


# ---------- preemption ----------
cache = {}


def active_logic(tls):
    program = traci.trafficlight.getProgram(tls)
    return next(l for l in traci.trafficlight.getAllProgramLogics(tls) if l.programID == program)


def green_phase(tls, link):
    """Find and cache the running program's phase that gives this link a green."""
    if (tls, link) not in cache:
        logic = active_logic(tls)
        cache[(tls, link)] = next(
            (i for i, p in enumerate(logic.phases) if p.state[link] in "Gg"), None)
    return cache[(tls, link)]


PREEMPT_PENDING: dict[str, tuple] = {}  # tls -> (until, program, phase): yellow before the green
PREEMPT_SINCE: dict[str, float] = {}    # tls -> first request on this approach (max presence)
PREEMPT_STALL = Stall(AMB)
PD_TRIGGERED: set[str] = set()          # PD: signals whose dynamic distance was reached (latched)


def pd_distance(tls, link, dist):
    """PD: (D, q, v) for the signal ahead. q = halting cars (< 0.1 m/s) on all lanes of the route
    edges from the ambulance up to this signal's stop line (only cars ahead of it on its own edge);
    v = max(ambulance speed, fraction * speed limit of its lane)."""
    lane = traci.vehicle.getLaneID(AMB)
    v = max(traci.vehicle.getSpeed(AMB), options.pd_speed_fraction * traci.lane.getMaxSpeed(lane))
    route, i = traci.vehicle.getRoute(AMB), traci.vehicle.getRouteIndex(AMB)
    stop_edge = traci.trafficlight.getControlledLinks(tls)[link][0][0].rsplit("_", 1)[0]
    pos = traci.vehicle.getLanePosition(AMB)
    q = 0
    for edge in route[i:]:
        if edge == route[i]:
            for ln in range(traci.edge.getLaneNumber(edge)):
                q += sum(1 for veh in traci.lane.getLastStepVehicleIDs(f"{edge}_{ln}")
                         if veh != AMB and traci.vehicle.getSpeed(veh) < 0.1
                         and traci.vehicle.getLanePosition(veh) > pos)
        else:
            q += traci.edge.getLastStepHaltingNumber(edge)
        if edge == stop_edge:
            break
    return dynamic_distance(v, q, options.pd_min, options.pd_max), q, v


def settle_preempt(t):
    """Switch to the requested green once its yellow is over. Called every step."""
    if CLEAR:
        return  # CLEAR.tick() does it
    for tls, (until, program, ph) in list(PREEMPT_PENDING.items()):
        if t >= until:
            del PREEMPT_PENDING[tls]
            traci.trafficlight.setProgram(tls, program)
            traci.trafficlight.setPhase(tls, ph)
            traci.trafficlight.setPhaseDuration(tls, PREEMPT_GREEN_SECONDS)


def preempt(t):
    """When the ambulance is close to a signal, request a short green phase.
    Like real systems, no request while the ambulance makes no progress (jam ahead) and
    none past MAX_PRESENCE on one approach; the 5 s green then runs out into the program."""
    upcoming = traci.vehicle.getNextTLS(AMB)
    for tls in set(PREEMPT_SINCE) - {item[0] for item in upcoming}:
        del PREEMPT_SINCE[tls]  # passed: a later approach starts a new count
    PD_TRIGGERED.intersection_update(item[0] for item in upcoming)
    if PREEMPT_STALL.update(t):
        return
    for tls, link, dist, state in upcoming:
        if tls in PREEMPT_PENDING or CLEAR and CLEAR.busy(tls):
            continue
        if PD:
            # Re-evaluated every step until it fires; then latched, so it holds like the fixed arm.
            if tls not in PD_TRIGGERED:
                if dist > options.pd_max:
                    continue
                d, q, v = pd_distance(tls, link, dist)
                if dist > d:
                    continue
                PD_TRIGGERED.add(tls)
                SIGNAL_EVENTS.extend([(t, tls, "fixed", "pd_D", d), (t, tls, "fixed", "pd_q", q),
                                      (t, tls, "fixed", "pd_v", v)])
        elif dist > PREEMPT_DISTANCE:
            continue
        if t - PREEMPT_SINCE.setdefault(tls, t) >= MAX_PRESENCE:
            continue
        if state in "Gg":
            if traci.trafficlight.getNextSwitch(tls) - t < PREEMPT_GREEN_SECONDS:
                traci.trafficlight.setPhaseDuration(tls, PREEMPT_GREEN_SECONDS)
                SIGNAL_EVENTS.append((t, tls, "fixed", "extend", PREEMPT_GREEN_SECONDS))
        else:
            ph = green_phase(tls, link)
            if ph is not None:
                # Same rule as the bubble: greens that the new phase cuts (or a running yellow)
                # get YELLOW seconds first, so fixed and bubble pay the same switching cost.
                current = traci.trafficlight.getRedYellowGreenState(tls)
                yellow = yellow_state(current, active_logic(tls).phases[ph].state)
                if CLEAR:  # min green, yellow, all-red first (clearance.py)
                    program = traci.trafficlight.getProgram(tls)

                    def final(tls=tls, program=program, ph=ph):
                        traci.trafficlight.setProgram(tls, program)
                        traci.trafficlight.setPhase(tls, ph)
                        traci.trafficlight.setPhaseDuration(tls, PREEMPT_GREEN_SECONDS)
                    CLEAR.request(tls, active_logic(tls).phases[ph].state, final, t, "PREEMPT")
                elif yellow != current or "y" in current.lower():
                    program = traci.trafficlight.getProgram(tls)
                    traci.trafficlight.setRedYellowGreenState(tls, yellow)
                    PREEMPT_PENDING[tls] = (t + YELLOW, program, ph)
                else:
                    traci.trafficlight.setPhase(tls, ph)
                    traci.trafficlight.setPhaseDuration(tls, PREEMPT_GREEN_SECONDS)
                SIGNAL_EVENTS.append((t, tls, "fixed", "switch", PREEMPT_GREEN_SECONDS))

# ---------- eden tek na simulacija ----------


def run_once():
    run_started_at = time.perf_counter()
    if not PREEMPT and options.force_cycle:
        set_normal_signal_cycles(GREEN_SECONDS, RED_SECONDS)
    t0 = dst = None
    ambulance_trip_seconds = None
    optimal_estimated_seconds = None
    last_plan, tracking = -1e9, False
    arrived_at = None
    bubble = None  # the bubble-style controllers share one interface
    if PREEMPT and options.controller == "bubble":
        bubble = DynamicBubble(net, AMB, options.bubble_lookahead, options.bubble_depth, SIGNAL_EVENTS)
    elif PREEMPT and options.controller == "bubble2":
        bubble = Bubble2(net, AMB, options.bubble_lookahead, options.bubble_depth, SIGNAL_EVENTS)
    elif PREEMPT and options.controller == "bubble3":
        bubble = Bubble3(net, AMB, options.bubble_lookahead, options.bubble_depth, SIGNAL_EVENTS,
                         options.bubble3_fixes)
    elif PREEMPT and options.controller == "bubble4":
        bubble = Bubble4(net, AMB, options.bubble_lookahead, options.bubble_depth, SIGNAL_EVENTS)
    elif PREEMPT and options.controller == "legacy":
        bubble = LegacyBubble(net, AMB, events=SIGNAL_EVENTS)
    if bubble and CLEAR:
        bubble.clear = CLEAR
    teleports = TeleportLog(net, AMB) if DATA_DIR else None
    traversed_edges = []
    traffic_metrics: dict[str, EdgeTrafficMetric] = {}
    traffic_sample_count = 0
    last_traffic_sample = -SMART_CITY_SAMPLE_INTERVAL
    # Advance SUMO one step at a time so routes and signals can be adjusted live.
    while (traci.simulation.getMinExpectedNumber() > 0
           and (options.end_time is None
                or traci.simulation.getTime() < options.end_time)):
        traci.simulationStep()
        t = traci.simulation.getTime()
        vehicle_ids = traci.vehicle.getIDList()  # one TraCI call per step
        ambulance_present = AMB in vehicle_ids
        if CLEAR:
            CLEAR.tick(t)
        if teleports:
            teleports.step(t, traci.simulation.getStartingTeleportIDList(), ambulance_present)
        if bubble:
            bubble.settle(t)  # finish yellow-then-release, also after the ambulance has left
        settle_preempt(t)
        if t - last_traffic_sample >= max(SMART_CITY_SAMPLE_INTERVAL, REPLAN):
            active_edge_ids = set()
            for vehicle_id in vehicle_ids:
                edge_id = traci.vehicle.getRoadID(vehicle_id)
                if edge_id in EDGES:
                    active_edge_ids.add(edge_id)
            traffic_metrics = collect_smart_city_metrics(
                active_edge_ids,
                traffic_metrics,
                traci.edge.getLastStepOccupancy,
                traci.edge.getWaitingTime,
            )
            traffic_sample_count += 1
            last_traffic_sample = t
        if ambulance_present:
            road_id = traci.vehicle.getRoadID(AMB)
            if road_id in EDGES and (
                not traversed_edges or traversed_edges[-1] != road_id
            ):
                traversed_edges.append(road_id)
        if GUI and ambulance_present:
            time.sleep(GUI_SLOWDOWN_SLEEP)

        if arrived_at is not None and options.stop_after_arrival >= 0 \
                and t >= arrived_at + options.stop_after_arrival:
            break  # cars' recovery window after the ambulance is over
        if AMB in traci.simulation.getArrivedIDList():
            arrived_at = t
            if bubble:
                bubble.release_all(t)
            if t0 is not None:
                ambulance_trip_seconds = t - t0
                print(f"{AMB}: duration = {ambulance_trip_seconds:.0f} s  [{tag}]")
            if options.end_time is None:
                break
        if not ambulance_present:
            continue
        if traci.vehicle.getSpeed(AMB) < 0.5 and int(t) % QUEUE_REPORT_EVERY == 0:
            head, n = AMB, 0
            while n < 50:
                ld = traci.vehicle.getLeader(head, 100)
                if not ld:
                    break
                head, n = ld[0], n + 1
            print(f"t={t:.0f} kolona={n} glava={head} lane={traci.vehicle.getLaneID(head)} "
                  f"v={traci.vehicle.getSpeed(head):.1f} wait={traci.vehicle.getWaitingTime(head):.0f} "
                  f"nextTLS={traci.vehicle.getNextTLS(head)[:1]}")

        if t0 is None:                            # First step where the ambulance is present.
            t0 = t
            sumo_route = traci.vehicle.getRoute(AMB)
            # Keep the original route's destination even when using our own route.
            dst = sumo_route[-1]
            print(f"SUMO ruta: {len(sumo_route)} ulici")
            print(f"signals on route: {len(traci.vehicle.getNextTLS(AMB))}")
        if GUI and not tracking:
            traci.gui.trackVehicle("View #0", AMB)
            traci.gui.setZoom("View #0", 1500)
            tracking = True

        # Recompute periodically using current edge travel times, not just at departure.
        if OWN_ROUTE and t - last_plan >= REPLAN:
            cur = traci.vehicle.getRoadID(AMB)
            if cur in EDGES and cur != dst:
                try:
                    cost = live_edge_costs()
                    dijkstra_path = None
                    if optimal_estimated_seconds is None:
                        dijkstra_path = plan(cost, cur, dst, "dijkstra")
                        optimal_estimated_seconds = sum(
                            cost(edge_id) for edge_id in dijkstra_path
                        )
                    path = (
                        dijkstra_path
                        if SEARCH_ALGORITHM == "dijkstra" and dijkstra_path
                        else plan(cost, cur, dst, SEARCH_ALGORITHM)
                    )
                    traci.vehicle.setRoute(AMB, path)
                    print(f"t={t:.0f}: tvoja ruta {len(path)} ulici")
                except (nx.NetworkXException, traci.TraCIException) as ex:
                    print("plan neuspesen:", ex)
                last_plan = t

        if bubble:
            bubble.step(t)
        elif PREEMPT:
            preempt(t)

    if bubble:
        bubble.finish(traci.simulation.getTime())
    if DATA_DIR:
        with open(os.path.join(DATA_DIR, "signals.csv"), "w") as f:
            f.write("time,tls,controller,event,seconds\n")
            f.writelines(f"{t:g},{tls},{c},{e},{sec:g}\n" for t, tls, c, e, sec in SIGNAL_EVENTS)
        teleports.write(os.path.join(DATA_DIR, "teleports.csv"))
        if CLEAR:
            CLEAR.write(os.path.join(DATA_DIR, "transitions.csv"))

    if traversed_edges:
        if ambulance_trip_seconds is not None:
            measured_trip = f"{ambulance_trip_seconds:.1f} simulation s"
        elif t0 is not None:
            elapsed = max(0, traci.simulation.getTime() - t0)
            measured_trip = f"incomplete; {elapsed:.1f} simulation s elapsed"
        else:
            measured_trip = "not started"
        pdf_parameters = {
            "Search algorithm": SEARCH_ALGORITHM.upper(),
            "Signal controller": options.controller if PREEMPT else "none",
            "Route objective": "Estimated travel time",
            "Replan interval": f"{REPLAN:g} s",
            "Traffic-light penalty": f"{TLS_PENALTY:g} s",
            "A* heuristic weight": f"{ASTAR_HEURISTIC_WEIGHT:g}",
            "Recorded road segments": str(len(traversed_edges)),
            "SmartCity traffic samples": str(traffic_sample_count),
            "Peak road occupancy": (
                f"{max((value[0] for value in traffic_metrics.values()), default=0.0):.1f}%"
            ),
            "Peak summed edge waiting": (
                f"{max((value[1] for value in traffic_metrics.values()), default=0.0):.1f} s"
            ),
            "Simulation wall time": f"{time.perf_counter() - run_started_at:.2f} s",
            "Measured ambulance trip": measured_trip,
            "Initial Dijkstra-optimal ETA": (
                f"{optimal_estimated_seconds:.1f} simulation s"
                if optimal_estimated_seconds is not None else "unavailable"
            ),
            **options.scenario_parameters,
        }
        pdf_path = write_route_pdf(
            net,
            traversed_edges,
            Path(options.route_pdf),
            MAP_NAME,
            pdf_parameters,
            traffic_metrics=traffic_metrics,
        )
        print(f"Ambulance route PDF: {pdf_path.resolve()}")
    else:
        print("No ambulance road segments were recorded; route PDF not created.")


while True:
    run_once()
    # Batch runs stop automatically; GUI runs can be restarted interactively.
    if not GUI or input("Enter = pak, q = izlez: ").strip().lower() == "q":
        break
    traci.load(args)
traci.close()
