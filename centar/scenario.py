"""Generate and run a configurable SUMO traffic scenario.

Example:
    python scenario.py --map skopje --vehicles 1200 --accident-probability 20 --gui
    python scenario.py --map skopjelite --demand census --start-hour 8 --gui
"""

import argparse
import importlib.util
import json
import os
import random
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from search_defaults import (
    load_search_defaults, non_negative_float, positive_float,
)

BASE_DIR = Path(__file__).resolve().parent
# Maps you can pass to --map: folder, SUMO network file, SUMO config file.
# To add a map, put its files in a folder and add one line here.
MAPS = {
    "centar": (BASE_DIR, "net.net.xml", "run.sumocfg"),
    "skopje": (BASE_DIR.parent / "skopje", "net.net.xml.gz", "skopje.sumocfg"),
    "skopjelite": (BASE_DIR.parent / "skopje", "skopjelite.net.xml", "skopjelite.sumocfg"),
    "newskopje": (BASE_DIR.parent / "newskopje", "newskopje.net.xml", "newskopje.sumocfg"),
    "centar_karposh": (BASE_DIR.parent / "centar_karposh", "net.net.xml", "run.sumocfg"),
}
# Maps cut from a bigger one: census demand is made on the big map and cut to them.
CUT_FROM = {"centar_karposh": "skopjelite"}
# Only this map uses its fixed ambulance trip (centar/amb.rou.xml); the others
# get a generated route that the --ambulance-* options control.
PRECONFIGURED_AMBULANCE_MAP = "centar"
# Ambulance top speed = 115% of each street's speed limit (speedDev 0 keeps it exact).
# centar/amb.rou.xml has the same values written by hand.
AMBULANCE_SPEED_FACTOR = 1.15


def find_sumo_tools() -> Path:
    candidates: list[Path] = []
    sumo_home = os.environ.get("SUMO_HOME")
    if sumo_home:
        home = Path(sumo_home).expanduser()
        candidates.extend((home / "tools", home))

    try:
        import sumolib
    except ImportError:
        pass
    else:
        candidates.append(Path(sumolib.__file__).resolve().parent.parent)

    sumo_spec = importlib.util.find_spec("sumo")
    if sumo_spec and sumo_spec.submodule_search_locations:
        for package_dir in sumo_spec.submodule_search_locations:
            candidates.append(Path(package_dir) / "tools")

    sumo_executable = shutil.which("sumo")
    if sumo_executable:
        install_root = Path(sumo_executable).resolve().parent.parent
        candidates.extend((
            install_root / "tools",
            install_root / "share" / "sumo" / "tools",
        ))

    candidates.extend((
        Path("/usr/share/sumo/tools"),
        Path("/usr/local/share/sumo/tools"),
        Path("/usr/lib/sumo/tools"),
        Path("/usr/lib64/sumo/tools"),
        Path("/opt/sumo/tools"),
    ))

    checked = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in checked:
            continue
        checked.add(candidate)
        if (candidate / "randomTrips.py").is_file():
            return candidate
    raise RuntimeError(
        "Cannot find SUMO's randomTrips.py tools. Install SUMO, or set SUMO_HOME "
        "to its installation directory (for example, /usr/share/sumo)."
    )


def add_random_blockage(
    route_file: Path,
    net,
    ambulance_file: Path,
    seed: int,
    duration: float,
) -> str:
    rng = random.Random(seed)
    tree = ET.parse(route_file)
    root = tree.getroot()
    ambulance_root = ET.parse(ambulance_file).getroot()
    ambulance = next(
        (vehicle for vehicle in ambulance_root if vehicle.get("id") == "amb0"),
        None,
    )
    if ambulance is None:
        raise RuntimeError(
            f"Could not find ambulance 'amb0' in {ambulance_file}")
    ambulance_depart = float(ambulance.get("depart", "0"))
    candidates = []

    for vehicle in root.findall("vehicle"):
        if float(vehicle.get("depart", "0")) >= ambulance_depart:
            continue
        route = vehicle.find("route")
        if route is None:
            continue
        for edge_id in route.get("edges", "").split():
            try:
                edge = net.getEdge(edge_id)
            except KeyError:
                continue
            lanes = [
                lane for lane in edge.getLanes()
                if lane.allows("passenger") and lane.getLength() >= 20
            ]
            if lanes:
                candidates.append((
                    vehicle,
                    rng.choice(lanes),
                    float(vehicle.get("depart", "0")),
                ))
                break

    if not candidates:
        raise RuntimeError(
            "Could not find a passenger vehicle route suitable for a blockage.")

    latest_depart = max(depart for _, _, depart in candidates)
    latest_vehicles = [
        candidate for candidate in candidates
        if abs(candidate[2] - latest_depart) < 1e-6
    ]
    vehicle, lane, _ = rng.choice(latest_vehicles)
    position = min(lane.getLength() - 5, max(5, lane.getLength() / 2))
    vehicle.set("color", "255,0,0")
    vehicle.append(ET.Element("stop", {
        "lane": lane.getID(),
        "endPos": f"{position:.2f}",
        "duration": str(duration),
    }))
    tree.write(route_file, encoding="UTF-8", xml_declaration=True)
    return vehicle.get("id", "unknown")


def generate_ambulance_route(
    net,
    network_file: Path,
    route_file: Path,
    seed: int,
    depart: float = 300,
    source_id: str | None = None,
    destination_id: str | None = None,
    source_coordinates: tuple[float, float] | None = None,
    destination_coordinates: tuple[float, float] | None = None,
    min_length: float = 8_000,
    min_edges: int = 30,
    min_signals: int = 0,
) -> tuple[str, str, int]:
    if source_id is not None and destination_id is not None:
        try:
            source = net.getEdge(source_id)
            destination = net.getEdge(destination_id)
        except KeyError as error:
            raise RuntimeError(
                f"Ambulance edge {error.args[0]!r} does not exist in {network_file}"
            ) from error
        for edge_id, edge in ((source_id, source), (destination_id, destination)):
            if not edge.allows("emergency"):
                raise RuntimeError(
                    f"Ambulance edge {edge_id!r} is not accessible to emergency vehicles"
                )
        path, _ = net.getFastestPath(source, destination, vClass="emergency")
        if not path:
            raise RuntimeError(
                f"No emergency-vehicle route connects {source_id!r} to "
                f"{destination_id!r} in {network_file}"
            )
    elif source_coordinates is not None and destination_coordinates is not None:
        def nearby_edges(coordinates: tuple[float, float]):
            latitude, longitude = coordinates
            x, y = net.convertLonLat2XY(longitude, latitude)
            return sorted(
                (
                    (distance, edge)
                    for edge, distance in net.getNeighboringEdges(x, y, 250)
                    if edge.allows("emergency")
                ),
                key=lambda item: item[0],
            )

        source_candidates = nearby_edges(source_coordinates)
        destination_candidates = nearby_edges(destination_coordinates)
        if not source_candidates or not destination_candidates:
            raise RuntimeError(
                "Could not find an emergency-accessible road within 250 meters "
                "of both ambulance coordinates"
            )

        candidate_pairs = [
            (source_distance + destination_distance, source_distance,
             destination_distance, source, destination)
            for source_distance, source in source_candidates
            for destination_distance, destination in destination_candidates
        ]
        candidate_pairs.sort(key=lambda candidate: candidate[0])
        selected_path = None
        for _, _, _, source, destination in candidate_pairs:
            path, _ = net.getFastestPath(
                source, destination, vClass="emergency"
            )
            if path:
                selected_path = source, destination, path
                break
        if selected_path is None:
            raise RuntimeError(
                "No emergency-vehicle route connects roads near the specified "
                "ambulance coordinates"
            )
        source, destination, path = selected_path
        source_id, destination_id = source.getID(), destination.getID()
    else:
        edges = [
            edge for edge in net.getEdges()
            if edge.allows("emergency") and edge.getLength() >= 100
        ]
        if len(edges) < 2:
            raise RuntimeError(
                f"Not enough emergency-accessible roads in {network_file}"
            )

        rng = random.Random(seed)
        selected_path = None
        for _ in range(2000):
            source, destination = rng.sample(edges, 2)
            path, length = net.getShortestPath(
                source, destination, vClass="emergency"
            )
            if path and len(path) >= min_edges and length >= min_length:
                # Long by distance, but driven on the fastest route.
                path, _ = net.getFastestPath(source, destination, vClass="emergency")
                signals = sum(e.getToNode().getType().startswith("traffic_light") for e in path)
                if signals < min_signals:
                    continue
                selected_path = source.getID(), destination.getID(), path
                break
        if selected_path is None:
            raise RuntimeError(
                f"Could not find a long, connected emergency-vehicle route with "
                f"{min_signals}+ signals in {network_file}"
            )

        source_id, destination_id, path = selected_path
    routes = ET.Element("routes")
    ET.SubElement(routes, "vType", {
        "id": "amb",
        "vClass": "emergency",
        "guiShape": "emergency",
        "speedFactor": f"{AMBULANCE_SPEED_FACTOR:g}",
        "speedDev": "0",
        "color": "1,0,0",
    })
    vehicle = ET.SubElement(routes, "vehicle", {
        "id": "amb0",
        "type": "amb",
        "depart": str(depart),
    })
    ET.SubElement(vehicle, "param", {
        "key": "has.bluelight.device",
        "value": "true",
    })
    # --car-rerouting is for cars only: the ambulance keeps the route we give it.
    ET.SubElement(vehicle, "param", {
        "key": "has.rerouting.device",
        "value": "false",
    })
    ET.SubElement(vehicle, "route", {
        "edges": " ".join(edge.getID() for edge in path),
    })
    ET.ElementTree(routes).write(
        route_file, encoding="UTF-8", xml_declaration=True)
    return source_id, destination_id, len(path)


def parse_args() -> argparse.Namespace:
    search_defaults = load_search_defaults()
    penalty_help = (
        "extra route cost in seconds per traffic light "
        f"(default: {search_defaults.traffic_light_penalty:g})"
        if search_defaults.traffic_light_penalty is not None
        else "extra route cost in seconds per traffic light "
        "(default: 0 with priority, otherwise 15)"
    )
    parser = argparse.ArgumentParser(
        description="Generate passenger traffic and run a configurable SUMO scenario."
    )
    parser.add_argument(
        "--map", choices=tuple(MAPS), default="centar",
        help="road network to simulate (default: centar)",
    )
    parser.add_argument("--vehicles", type=int,
                        help="number of passenger vehicles to generate (default: 1200 with "
                             "--demand random; from official statistics with --demand census)")
    parser.add_argument(
        "--demand", choices=("random", "census"), default="random",
        help="random: SUMO randomTrips on any road; census: trips between Skopje "
             "municipalities from Census/enterprise statistics (Skopje maps only)",
    )
    parser.add_argument(
        "--start-hour", type=float, default=8,
        help="clock time at simulation second 0, used by --demand census for the "
             "hourly profile and travel direction (default: 8)",
    )
    parser.add_argument(
        "--demand-scale", type=positive_float, default=1.0,
        help="multiplier on the statistics-based vehicle count of --demand census "
             "when --vehicles is not given (default: 1)",
    )
    parser.add_argument("--duration", type=positive_float, default=1800,
                        help="traffic generation and maximum simulation time in seconds (default: 1800)")
    parser.add_argument(
        "--ambulance-from",
        help="Skopje network edge ID where the ambulance starts (default: random)",
    )
    parser.add_argument(
        "--ambulance-to",
        help="Skopje network edge ID where the ambulance ends (default: random)",
    )
    parser.add_argument(
        "--ambulance-from-coordinates",
        nargs=2,
        type=float,
        metavar=("LAT", "LON"),
        help="Skopje ambulance start coordinates in latitude, longitude order",
    )
    parser.add_argument(
        "--ambulance-to-coordinates",
        nargs=2,
        type=float,
        metavar=("LAT", "LON"),
        help="Skopje ambulance destination coordinates in latitude, longitude order",
    )
    parser.add_argument(
        "--ambulance-depart", type=non_negative_float, default=300,
        help="ambulance departure time in seconds (default: 300)",
    )
    parser.add_argument("--accident-probability", type=float, default=20,
                        help="chance from 0 to 100%% of one stopped-vehicle blockage (default: 20)")
    parser.add_argument("--accident-duration", type=positive_float, default=60,
                        help="blockage duration in seconds (default: 60)")
    parser.add_argument("--seed", type=int, default=1,
                        help="random seed for reproducible traffic and blockage (default: 1)")
    parser.add_argument(
        "--green-seconds", type=positive_float, default=25,
        help="contribution to target full-cycle duration; combined with red seconds (default: 25)",
    )
    parser.add_argument(
        "--red-seconds", type=positive_float, default=25,
        help="contribution to target full-cycle duration; yellow is preserved (default: 25)",
    )
    parser.add_argument(
        "--force-cycle", action="store_true",
        help="without signal priority, rewrite every signal to the green+red cycle "
             "(default: keep the network's own signal programs)",
    )
    parser.add_argument(
        "--sumo-route", action="store_true",
        help="keep the ambulance's fastest route from departure; no live replanning",
    )
    parser.add_argument(
        "--controller", choices=("fixed", "bubble"), default="fixed",
        help="signal priority: fixed (green within 120 m) or bubble (clear the next "
             "3 route junctions and their neighbours early); needs priority on",
    )
    parser.add_argument(
        "--random-ambulance", action="store_true",
        help="centar: replace the fixed ambulance trip with a random one chosen by --seed",
    )
    parser.add_argument("--preempt-distance", type=float, default=120,
                        help="fixed preemption: request green this close to a signal [m] (default: 120)")
    parser.add_argument("--bubble-lookahead", type=int, default=3,
                        help="bubble: signals on the route to clear ahead (default: 3)")
    parser.add_argument("--bubble-depth", type=int, default=1,
                        help="bubble: neighbour rings around those junctions (default: 1)")
    parser.add_argument("--route-cost", choices=("live", "bubble"), default="live",
                        help="own ambulance route: live = cars' travel time now; bubble = the bubble's "
                             "predicted time on roads that end at a signal (needs --controller bubble)")
    parser.add_argument("--car-rerouting", type=float, default=0,
                        help="cars re-route around jams every N s, the ambulance never (default: 0 = fixed routes)")
    parser.add_argument("--car-routing-algorithm", choices=("dijkstra", "astar", "CH", "CHWrapper"), default="dijkstra",
                        help="SUMO router for the cars' rerouting (astar avoids a SUMO crash; default: dijkstra)")
    parser.add_argument("--stop-after-arrival", type=float, default=-1,
                        help="end the run this many s after the ambulance arrives (default: -1 = run to --duration)")
    parser.add_argument(
        "--ambulance-model", choices=("bluelight", "plain"), default="bluelight",
        help="bluelight: may pass red, other cars form a rescue lane; "
             "plain: stops at red like any car (default: bluelight)",
    )
    parser.add_argument(
        "--search-algorithm",
        choices=("dijkstra", "astar"),
        default=search_defaults.search_algorithm,
        help=(
            "route search algorithm "
            f"(default: {search_defaults.search_algorithm})"
        ),
    )
    parser.add_argument(
        "--replan-interval", type=positive_float,
        default=search_defaults.replan_interval,
        help=(
            "recompute the ambulance route every N seconds "
            f"(default: {search_defaults.replan_interval:g})"
        ),
    )
    parser.add_argument(
        "--traffic-light-penalty", type=non_negative_float,
        default=search_defaults.traffic_light_penalty,
        help=penalty_help,
    )
    parser.add_argument(
        "--astar-heuristic-weight", type=non_negative_float,
        default=search_defaults.astar_heuristic_weight,
        help=(
            "A* heuristic multiplier; values above 1 may trade optimality "
            f"for speed (default: {search_defaults.astar_heuristic_weight:g})"
        ),
    )
    parser.add_argument("--output-dir", default="scenario-output",
                        help="directory for generated scenario files")
    parser.add_argument(
        "--compare-time",
        action="store_true",
        help="run the same headless scenario on Skopje and Skopje Lite and compare total wall time",
    )
    parser.add_argument("--gui", action="store_true",
                        help="show the simulation in SUMO-GUI")
    signal_group = parser.add_mutually_exclusive_group()
    signal_group.add_argument("--preempt", action="store_true",
                              help="give the ambulance traffic-light priority")
    signal_group.add_argument("--no-preempt", action="store_true",
                              help="keep normal traffic-light cycles")
    options = parser.parse_args()

    if options.vehicles is None and options.demand == "random":
        options.vehicles = 1200
    if options.vehicles is not None and options.vehicles <= 0:
        parser.error("--vehicles must be greater than zero")
    if not 0 <= options.start_hour < 24:
        parser.error("--start-hour must be from 0 to below 24")
    if options.demand == "census" and options.map == PRECONFIGURED_AMBULANCE_MAP:
        parser.error(f"--demand census needs a Skopje map, not --map {options.map}")
    if options.duration <= options.ambulance_depart:
        parser.error("--duration must exceed --ambulance-depart")
    edge_options_set = (
        options.ambulance_from is not None or options.ambulance_to is not None
    )
    coordinate_options_set = (
        options.ambulance_from_coordinates is not None
        or options.ambulance_to_coordinates is not None
    )
    if (options.ambulance_from is None) != (options.ambulance_to is None):
        parser.error(
            "--ambulance-from and --ambulance-to must be provided together")
    if (
        options.ambulance_from_coordinates is None
    ) != (
        options.ambulance_to_coordinates is None
    ):
        parser.error(
            "--ambulance-from-coordinates and --ambulance-to-coordinates "
            "must be provided together"
        )
    if edge_options_set and coordinate_options_set:
        parser.error(
            "Use either ambulance edge IDs or coordinate pairs, not both"
        )
    if options.map == PRECONFIGURED_AMBULANCE_MAP and (
        edge_options_set or coordinate_options_set
    ):
        parser.error(
            "Ambulance start/destination options "
            f"are not supported with --map {PRECONFIGURED_AMBULANCE_MAP}"
        )
    if not 0 <= options.accident_probability <= 100:
        parser.error("--accident-probability must be between 0 and 100")
    if options.compare_time and options.map == PRECONFIGURED_AMBULANCE_MAP:
        parser.error("--compare-time requires --map skopje or --map skopjelite")
    if options.compare_time and options.gui:
        parser.error("--compare-time runs headless for a meaningful timing comparison")
    return options


def read_trip_time(tripinfo_file: Path) -> float | None:
    """Ambulance (amb0) trip duration in seconds, or None if it never arrived."""
    with tripinfo_file.open("rb") as tripinfo:
        for _, entry in ET.iterparse(tripinfo, events=("end",)):
            if entry.tag == "tripinfo" and entry.get("id") == "amb0":
                duration = entry.get("duration")
                if duration is None or float(entry.get("arrival", 0)) < 0:
                    return None  # still driving at the end (write-unfinished)
                return float(duration)
    return None


def run_map_time_comparison(options: argparse.Namespace) -> None:
    map_dir = MAPS["skopje"][0]
    comparison_dir = Path(options.output_dir)
    if not comparison_dir.is_absolute():
        comparison_dir = map_dir / comparison_dir
    comparison_dir.mkdir(parents=True, exist_ok=True)

    original_args = sys.argv[1:]
    child_args = []
    index = 0
    while index < len(original_args):
        argument = original_args[index]
        if argument in ("--map", "--output-dir"):
            index += 2
            continue
        if argument.startswith("--map=") or argument.startswith("--output-dir="):
            index += 1
            continue
        if argument == "--compare-time":
            index += 1
            continue
        child_args.append(argument)
        index += 1

    elapsed_by_map = {}
    for map_name in ("skopje", "skopjelite"):
        print(f"\nRunning the same scenario on {map_name}...")
        run_started = time.perf_counter()
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                *child_args,
                "--map",
                map_name,
                "--output-dir",
                str(comparison_dir / map_name),
            ],
            check=True,
        )
        elapsed_by_map[map_name] = time.perf_counter() - run_started

    max_trip_time = options.duration - options.ambulance_depart
    ambulance_trip_times = {}
    for map_name in ("skopje", "skopjelite"):
        trip_time = read_trip_time(comparison_dir / map_name / "tripinfo.xml")
        ambulance_trip_times[map_name] = (
            f"Not completed ({max_trip_time:g} s limit)" if trip_time is None
            else f"{trip_time:.1f} s"
        )

    from route_pdf import write_runtime_comparison_pdf

    report_path = write_runtime_comparison_pdf(
        comparison_dir / "runtime-comparison.pdf",
        elapsed_by_map,
        ambulance_trip_times,
        {
            "Passenger vehicles": str(options.vehicles or "from statistics"),
            "Demand model": options.demand,
            "Simulation duration": f"{options.duration:g} s",
            "Seed": str(options.seed),
        },
    )
    saved_seconds = elapsed_by_map["skopje"] - elapsed_by_map["skopjelite"]
    saved_percent = saved_seconds / elapsed_by_map["skopje"] * 100
    print(f"\nSkopje wall time: {elapsed_by_map['skopje']:.2f} s")
    print(f"Skopje Lite wall time: {elapsed_by_map['skopjelite']:.2f} s")
    print(f"Time saved: {saved_seconds:.2f} s ({saved_percent:.1f}%)")
    print(f"Comparison PDF: {report_path.resolve()}")


def main() -> None:
    options = parse_args()
    if options.compare_time:
        run_map_time_comparison(options)
        return

    map_dir, network_name, config_name = MAPS[options.map]
    own_ambulance_route = (
        options.map != PRECONFIGURED_AMBULANCE_MAP or options.random_ambulance)
    output_dir = Path(options.output_dir)
    if not output_dir.is_absolute():
        output_dir = map_dir / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    tools_dir = find_sumo_tools()
    sys.path.insert(0, str(tools_dir))
    child_env = os.environ.copy()
    existing_pythonpath = child_env.get("PYTHONPATH")
    child_env["PYTHONPATH"] = os.pathsep.join(
        part for part in (str(tools_dir), existing_pythonpath) if part
    )
    child_env["SUMO_HOME"] = str(tools_dir.parent)
    packaged_sumo_bin = tools_dir.parent / "bin"
    if packaged_sumo_bin.is_dir():
        child_env["PATH"] = os.pathsep.join((
            str(packaged_sumo_bin),
            child_env.get("PATH", ""),
        ))

    trips_file = output_dir / "passenger.trips.xml"
    routes_file = output_dir / "passenger.rou.xml"
    ambulance_file = (
        output_dir / "ambulance.rou.xml"
        if own_ambulance_route
        else BASE_DIR / "amb.rou.xml"
    )
    tripinfo_file = output_dir / "tripinfo.xml"
    network_file = map_dir / network_name
    config_file = map_dir / config_name
    census_demand = options.demand == "census"
    if options.vehicles is None:  # census demand without an explicit count
        from demand import realistic_vehicle_count
        options.vehicles = realistic_vehicle_count(
            options.start_hour, options.duration, options.demand_scale)

    add_blockage = (
        random.Random(options.seed + 1).random() < options.accident_probability / 100
    )
    net = None
    if own_ambulance_route or add_blockage or census_demand:
        import sumolib  # reading a big network is slow, so it is read only once
        net = sumolib.net.readNet(str(network_file))

    if census_demand and options.map in CUT_FROM:
        from demand import cut_city_demand
        city_dir, city_name, _ = MAPS[CUT_FROM[options.map]]
        city_net = sumolib.net.readNet(str(city_dir / city_name))
        summary = cut_city_demand(city_net, city_dir / city_name, network_file, output_dir,
                                  routes_file, options.vehicles, options.duration,
                                  options.start_hour, options.seed, tools_dir, child_env)
        print(f"Census demand from {options.start_hour:g}:00: {summary['city_routed']} city "
              f"trips routed, {summary['cut']} of them cross {options.map}.")
    elif census_demand:
        from demand import generate_trips
        summary = generate_trips(net, trips_file, options.vehicles, options.duration,
                                 options.start_hour, options.seed)
        print(
            f"Census demand from {options.start_hour:g}:00: {summary['internal']} trips "
            f"between municipalities, {summary['from outside']} entering and "
            f"{summary['to outside']} leaving through "
            f"{sum(summary['gateways'])} border roads."
        )
        subprocess.run([
            "duarouter", "-n", str(network_file), "-r", str(trips_file),
            "-o", str(routes_file), "--seed", str(options.seed),
            "--ignore-errors", "--no-step-log", "--no-warnings",
        ], cwd=map_dir, env=child_env, check=True)
    else:
        period = options.duration / options.vehicles
        subprocess.run([
            sys.executable, str(tools_dir / "randomTrips.py"),
            "-n", str(network_file),
            "-o", str(trips_file),
            "-r", str(routes_file),
            "-s", str(options.seed),
            "-b", "0",
            "-e", str(options.duration - period / 2),
            "-p", str(period),
            "--vehicle-class", "passenger",
            "--validate",
        ], cwd=map_dir, env=child_env, check=True)

    route_root = ET.parse(routes_file).getroot()
    generated_count = sum(vehicle.tag == "vehicle" for vehicle in route_root)
    if census_demand and options.map in CUT_FROM:
        options.vehicles = generated_count  # only the trips that cross this map
    elif census_demand:
        # A few trips can fall on roads with no connection; duarouter drops those.
        if generated_count < 0.95 * options.vehicles:
            raise RuntimeError(
                f"Only {generated_count} of {options.vehicles} census trips could be routed.")
    elif generated_count != options.vehicles:
        raise RuntimeError(
            f"SUMO generated {generated_count} vehicles; requested {options.vehicles}."
        )

    source_id = destination_id = None
    if own_ambulance_route:
        source_id, destination_id, route_length = generate_ambulance_route(
            net,
            network_file,
            ambulance_file,
            options.seed + 2,
            depart=options.ambulance_depart,
            source_id=options.ambulance_from,
            destination_id=options.ambulance_to,
            source_coordinates=(
                tuple(options.ambulance_from_coordinates)
                if options.ambulance_from_coordinates is not None else None
            ),
            destination_coordinates=(
                tuple(options.ambulance_to_coordinates)
                if options.ambulance_to_coordinates is not None else None
            ),
            # Centar is small: a "long" random trip there is 1.5 km and 10 roads.
            **({"min_length": 1_500, "min_edges": 10}
               if options.map == PRECONFIGURED_AMBULANCE_MAP else
               # A trip on side streets alone would give the signal controllers nothing to do.
               {"min_length": 2_500, "min_edges": 15, "min_signals": 5}
               if options.map in CUT_FROM else {}),
        )
        print(
            f"Skopje ambulance route: {source_id} -> {destination_id} "
            f"({route_length} roads)."
        )

    if options.ambulance_model == "plain" or not own_ambulance_route:
        # Work on a copy: strip the bluelight device and/or set the preconfigured trip's depart.
        ambulance_root = ET.parse(ambulance_file)
        for parent in ambulance_root.iter():
            if parent.get("id") == "amb0":
                parent.set("depart", f"{options.ambulance_depart:g}")
            if options.ambulance_model == "plain":
                for param in parent.findall("param"):
                    if param.get("key") == "has.bluelight.device":
                        parent.remove(param)
        ambulance_file = output_dir / "ambulance.rou.xml"
        ambulance_root.write(ambulance_file, encoding="UTF-8", xml_declaration=True)

    accident_id = None
    if add_blockage:
        accident_id = add_random_blockage(
            routes_file, net, ambulance_file,
            options.seed + 1, options.accident_duration
        )
        print(
            f"Scenario blockage: vehicle {accident_id} stops for "
            f"{options.accident_duration:g} seconds."
        )
    else:
        print("Scenario blockage: none.")

    preemption_enabled = (
        options.preempt or not options.no_preempt and not options.gui
    )
    if own_ambulance_route:
        start_request = (
            f"{options.ambulance_from_coordinates[0]:g}, "
            f"{options.ambulance_from_coordinates[1]:g} (lat, lon)"
            if options.ambulance_from_coordinates is not None
            else options.ambulance_from or "random"
        )
        destination_request = (
            f"{options.ambulance_to_coordinates[0]:g}, "
            f"{options.ambulance_to_coordinates[1]:g} (lat, lon)"
            if options.ambulance_to_coordinates is not None
            else options.ambulance_to or "random"
        )
    else:
        start_request = destination_request = "preconfigured route"
    scenario_parameters = {
        "Map": options.map.title(),
        "Run mode": "GUI" if options.gui else "Headless",
        "Passenger vehicles": str(generated_count),
        "Demand model": (
            f"census, from {options.start_hour:g}:00" if census_demand else "random"),
        "Ambulance speed": f"{AMBULANCE_SPEED_FACTOR:.0%} of speed limit",
        "Duration": f"{options.duration:g} s",
        "Seed": str(options.seed),
        "Ambulance departure": f"{options.ambulance_depart:g} s",
        "Start input": start_request,
        "Destination input": destination_request,
        "Start edge": source_id or "preconfigured",
        "Destination edge": (
            destination_id or "preconfigured"
        ),
        "Blockage probability": f"{options.accident_probability:g}%",
        "Blockage duration": f"{options.accident_duration:g} s",
        "Blockage inserted": accident_id or "none",
        "Signal priority": "enabled" if preemption_enabled else "disabled",
        "Ambulance model": options.ambulance_model,
        "Ambulance route": "fixed fastest" if options.sumo_route else "live replanning",
        "Green cycle setting": f"{options.green_seconds:g} s",
        "Red cycle setting": f"{options.red_seconds:g} s",
        "Output directory": str(options.output_dir),
    }

    command = [
        sys.executable, str(BASE_DIR / "control.py"),
        "--config-file", str(config_file),
        "--network-file", str(network_file),
        "--ambulance-route", str(ambulance_file),
        "--passenger-routes", str(routes_file),
        "--tripinfo-output", str(tripinfo_file),
        "--route-pdf", str(output_dir / "ambulance-route.pdf"),
        "--map-name", options.map.title(),
        "--search-algorithm", options.search_algorithm,
        "--replan-interval", str(options.replan_interval),
        "--astar-heuristic-weight", str(options.astar_heuristic_weight),
        "--scenario-parameters", json.dumps(scenario_parameters),
        "--end-time", str(options.duration),
        "--green-seconds", str(options.green_seconds),
        "--red-seconds", str(options.red_seconds),
        "--ambulance-model", options.ambulance_model,
        "--controller", options.controller,
        "--route-cost", options.route_cost,
        "--preempt-distance", f"{options.preempt_distance:g}",
        "--bubble-lookahead", str(options.bubble_lookahead),
        "--bubble-depth", str(options.bubble_depth),
    ]
    if options.force_cycle:
        command.append("--force-cycle")
    if options.car_rerouting > 0:
        command.extend(["--car-rerouting", f"{options.car_rerouting:g}",
                        "--car-routing-algorithm", options.car_routing_algorithm])
    if options.sumo_route:
        command.append("--sumo-route")
    if options.stop_after_arrival >= 0:
        command.extend(["--stop-after-arrival", f"{options.stop_after_arrival:g}"])
    if options.traffic_light_penalty is not None:
        command.extend([
            "--traffic-light-penalty",
            str(options.traffic_light_penalty),
        ])
    if options.gui:
        command.append("--gui")
    if options.preempt:
        command.append("--preempt")
    elif options.no_preempt:
        command.append("--no-preempt")

    print(
        f"Generated {generated_count} passenger vehicles (seed {options.seed}).")
    print(f"Scenario files: {output_dir}")
    # Become the simulation instead of waiting for it: frees this process's copy of the network
    # (~0.35 GB on Skopje Lite), so more runs fit in RAM. The exit code is the simulation's.
    sys.stdout.flush()
    sys.stderr.flush()
    os.chdir(map_dir)
    os.execve(command[0], command, child_env)


if __name__ == "__main__":
    main()
