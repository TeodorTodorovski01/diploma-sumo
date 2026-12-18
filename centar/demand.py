"""Census-based passenger demand for the Skopje maps ("--demand census").

Instead of random start/end roads, trips start in each City of Skopje
municipality in proportion to its car-driver commuters (Census 2021) and end in
proportion to its estimated jobs (active enterprises 2024), linked by a
doubly-constrained gravity model. Departure times follow an hourly profile, and
the direction of travel (home->work or work->home) depends on the clock hour.
Some trips enter or leave through the network edge (external traffic).

Data: skopje/demand/zones.csv (official statistics, editable) and
skopje/demand/municipalities.geojson (OpenStreetMap boundaries).
See reports/Skopje realistic traffic demand.pdf for the method and sources.
"""

import bisect
import csv
import json
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

from matplotlib.path import Path as Polygon

DATA_DIR = Path(__file__).resolve().parent.parent / "skopje" / "demand"
ZONES_FILE = DATA_DIR / "zones.csv"
BOUNDARIES_FILE = DATA_DIR / "municipalities.geojson"

# ---------- assumptions you may want to change (replace with measured data) ----------
# Average staff per enterprise size class (0, 1-9, 10-19, 20-49, 50-249, 250+): turns
# enterprise counts into estimated jobs. Enterprises are counted at their registered
# seat, so Centar is probably over-stated.
STAFF_PER_SIZE_CLASS = (0, 4, 14.5, 34.5, 150, 500)
# Gravity model: higher beta = people prefer closer destinations (per km straight line).
GRAVITY_BETA_PER_KM = 0.15
# Car trips per day per car-driver commuter: 2 commute legs x 1.5 for other purposes.
CAR_TRIPS_PER_COMMUTER = 3.0
# Share of all car trips that enter or leave through the network edge. Replace with
# TDPS counts on the A1/A2/A4 approaches.
EXTERNAL_SHARE = 0.15
# Roads faster than this are not used as trip start/end points (motorways, ring road).
MAX_LOCAL_SPEED = 80 / 3.6
# A dead-end road at the network border at least this fast counts as a city gateway.
MIN_GATEWAY_SPEED = 60 / 3.6
# Relative car traffic per clock hour 0..23. Temporary proxy from national injury
# accidents per hour, 2025 (MAKStat T_47b); replace with the TDPS hourly profile.
HOURLY_PROFILE = (
    58.5, 58.5, 58.5, 58.5, 29.5, 29.5, 100.5, 100.5, 167.5, 167.5, 229.5, 229.5,
    292.5, 292.5, 334.0, 334.0, 287.5, 287.5, 253.5, 253.5, 197.5, 197.5, 121.0, 121.0,
)
# Share of trips going home->work in each clock hour (the rest go work->home).
def home_to_work_share(hour: int) -> float:
    if 6 <= hour < 10:
        return 0.8
    if 14 <= hour < 19:
        return 0.2
    return 0.5


def load_zones() -> list[dict]:
    """Statistics and boundary polygon (lon/lat) for each municipality."""
    boundaries = {
        feature["properties"]["name"]: feature["geometry"]
        for feature in json.loads(BOUNDARIES_FILE.read_text(encoding="utf-8"))["features"]
    }
    zones = []
    with ZONES_FILE.open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            enterprises = [int(row[key]) for key in (
                "enterprises_0", "enterprises_1_9", "enterprises_10_19",
                "enterprises_20_49", "enterprises_50_249", "enterprises_250_plus")]
            geometry = boundaries[row["municipality"]]
            rings = (geometry["coordinates"] if geometry["type"] == "Polygon"
                     else [ring for polygon in geometry["coordinates"] for ring in polygon])
            zones.append({
                "name": row["municipality"],
                "productions": float(row["car_driver_commuters_2021"]),
                "attractions": sum(n * s for n, s in zip(enterprises, STAFF_PER_SIZE_CLASS)),
                "outer_ring": rings[0],
            })
    return zones


def daily_car_trips(zones: list[dict]) -> float:
    internal = sum(zone["productions"] for zone in zones) * CAR_TRIPS_PER_COMMUTER
    return internal / (1 - EXTERNAL_SHARE)


def window_share(start_hour: float, duration: float) -> float:
    """Share of a day's traffic that departs in [start_hour, start_hour + duration s)."""
    total = sum(HOURLY_PROFILE)
    share, clock, end = 0.0, start_hour, start_hour + duration / 3600
    while clock < end - 1e-9:
        next_clock = min(end, math.floor(clock) + 1)
        share += HOURLY_PROFILE[int(clock) % 24] * (next_clock - clock) / total
        clock = next_clock
    return share


def realistic_vehicle_count(start_hour: float, duration: float, scale: float = 1.0) -> int:
    return max(1, round(daily_car_trips(load_zones()) * window_share(start_hour, duration) * scale))


def _furness(productions, attractions, cost, beta, iterations=50):
    """Doubly-constrained gravity model: rows sum to productions, columns to attractions."""
    n = len(productions)
    scale = sum(productions) / sum(attractions)
    attractions = [a * scale for a in attractions]
    deterrence = [[math.exp(-beta * cost[i][j]) for j in range(n)] for i in range(n)]
    row_factor, col_factor = [1.0] * n, [1.0] * n
    for _ in range(iterations):
        for i in range(n):
            row_factor[i] = 1 / sum(
                col_factor[j] * attractions[j] * deterrence[i][j] for j in range(n))
        for j in range(n):
            col_factor[j] = 1 / sum(
                row_factor[i] * productions[i] * deterrence[i][j] for i in range(n))
    return [[row_factor[i] * productions[i] * col_factor[j] * attractions[j] * deterrence[i][j]
             for j in range(n)] for i in range(n)]


def _weighted_picker(rng, items, weights):
    cumulative, total = [], 0.0
    for weight in weights:
        total += weight
        cumulative.append(total)
    def pick():
        return items[bisect.bisect_left(cumulative, rng.random() * total)]
    return pick


def generate_trips(net, trips_file: Path, vehicles: int, duration: float,
                   start_hour: float, seed: int) -> dict:
    """Write `vehicles` passenger trips (sorted by departure) and return a summary."""
    rng = random.Random(seed)
    zones = load_zones()
    polygons = [Polygon([net.convertLonLat2XY(lon, lat) for lon, lat in zone["outer_ring"]])
                for zone in zones]

    zone_edges = [[] for _ in zones]
    sources, sinks = [], []
    for edge in net.getEdges():
        if not edge.allows("passenger") or edge.getFunction() == "internal":
            continue
        shape = edge.getShape()
        x, y = shape[len(shape) // 2]
        if edge.getSpeed() <= MAX_LOCAL_SPEED and edge.getLength() >= 10:
            for index, polygon in enumerate(polygons):
                if polygon.contains_point((x, y)):
                    zone_edges[index].append(edge)
                    break
        if edge.getSpeed() >= MIN_GATEWAY_SPEED:
            if not any(e.allows("passenger") for e in edge.getFromNode().getIncoming()):
                sources.append(edge)
            if not any(e.allows("passenger") for e in edge.getToNode().getOutgoing()):
                sinks.append(edge)

    active = [i for i, edges in enumerate(zone_edges) if edges]
    if not active:
        raise RuntimeError("No road of this network lies inside the Skopje municipalities.")
    centroids = {}
    for i in active:
        points = [e.getShape()[len(e.getShape()) // 2] for e in zone_edges[i]]
        centroids[i] = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
    # Intra-zone trips use the average distance of the zone's roads to its centre.
    spread = {i: sum(math.dist(e.getShape()[len(e.getShape()) // 2], centroids[i]) for e in zone_edges[i])
              / len(zone_edges[i]) for i in active}
    cost_km = [[(spread[i] if i == j else math.dist(centroids[i], centroids[j])) / 1000
                for j in active] for i in active]
    matrix = _furness([zones[i]["productions"] for i in active],
                      [zones[i]["attractions"] for i in active], cost_km, GRAVITY_BETA_PER_KM)

    pairs = [(i, j) for i in active for j in active]
    flows = [matrix[a][b] for a in range(len(active)) for b in range(len(active))]
    pick_home_work = _weighted_picker(rng, pairs, flows)
    pick_home = _weighted_picker(rng, active, [zones[i]["productions"] for i in active])
    pick_work = _weighted_picker(rng, active, [zones[i]["attractions"] for i in active])
    edge_pickers = {i: _weighted_picker(rng, zone_edges[i], [e.getLength() for e in zone_edges[i]])
                    for i in active}
    external_share = EXTERNAL_SHARE if sources and sinks else 0.0

    # Departure times follow the hourly profile inside the simulated window.
    hours, weights = [], []
    clock, end = start_hour, start_hour + duration / 3600
    while clock < end - 1e-9:
        next_clock = min(end, math.floor(clock) + 1)
        hours.append((clock, next_clock))
        weights.append(HOURLY_PROFILE[int(clock) % 24] * (next_clock - clock))
        clock = next_clock
    pick_hour = _weighted_picker(rng, hours, weights)

    trips, counts = [], {"internal": 0, "from outside": 0, "to outside": 0}
    for _ in range(vehicles):
        hour_start, hour_end = pick_hour()
        clock = rng.uniform(hour_start, hour_end)
        to_work = rng.random() < home_to_work_share(int(clock) % 24)
        if rng.random() < external_share:
            # Half are in-commuters (gateway <-> job), half out-commuters (home <-> gateway).
            in_commuter = rng.random() < 0.5
            inside = edge_pickers[pick_work() if in_commuter else pick_home()]()
            entering = in_commuter == to_work
            from_edge, to_edge = (rng.choice(sources), inside) if entering else (inside, rng.choice(sinks))
            counts["from outside" if entering else "to outside"] += 1
        else:
            home, work = pick_home_work()
            origin, destination = (home, work) if to_work else (work, home)
            from_edge, to_edge = edge_pickers[origin](), edge_pickers[destination]()
            if from_edge is to_edge:
                to_edge = edge_pickers[destination]()
            counts["internal"] += 1
        depart = (clock - start_hour) * 3600
        trips.append((depart, from_edge.getID(), to_edge.getID()))

    trips.sort()
    root = ET.Element("routes")
    ET.SubElement(root, "vType", {"id": "passenger", "vClass": "passenger"})
    for index, (depart, from_id, to_id) in enumerate(trips):
        ET.SubElement(root, "trip", {"id": f"p{index}", "type": "passenger",
                                     "depart": f"{depart:.2f}", "from": from_id, "to": to_id})
    ET.ElementTree(root).write(trips_file, encoding="UTF-8", xml_declaration=True)
    return {
        "zones": [zones[i]["name"] for i in active],
        "gateways": (len(sources), len(sinks)),
        **counts,
    }


# Cut routes keep their entry time into the smaller map from free-flow speeds times this
# factor; 0.8 allows for some congestion on the way in.
CUT_SPEED_FACTOR = 0.8


def cut_city_demand(city_net, city_net_file: Path, sub_net_file: Path, work_dir: Path,
                    routes_file: Path, vehicles: int, duration: float, start_hour: float,
                    seed: int, tools_dir: Path, env: dict) -> dict:
    """City-wide census trips, routed on the city net, cut to the part inside a smaller
    net (same edge IDs), so through-traffic is included. Returns generate_trips' summary
    plus the number of cut routes."""
    import subprocess
    import sys
    env = {**env, "SUMO_HOME": env.get("SUMO_HOME") or str(Path(tools_dir).parent)}  # cutRoutes needs it
    city_trips, city_routes = work_dir / "city.trips.xml", work_dir / "city.rou.xml"
    summary = generate_trips(city_net, city_trips, vehicles, duration, start_hour, seed)
    subprocess.run(["duarouter", "-n", str(city_net_file), "-r", str(city_trips),
                    "-o", str(city_routes), "--seed", str(seed), "--ignore-errors",
                    "--no-step-log", "--no-warnings"], env=env, check=True)
    subprocess.run([sys.executable, str(tools_dir / "route" / "cutRoutes.py"),
                    str(sub_net_file), str(city_routes), "-o", str(routes_file),
                    "--orig-net", str(city_net_file), "--speed-factor", str(CUT_SPEED_FACTOR),
                    "--min-length", "2", "--disconnected-action", "discard"],
                   env=env, check=True, stdout=subprocess.DEVNULL)
    root = ET.parse(routes_file).getroot()
    summary["cut"] = sum(v.tag == "vehicle" for v in root)
    summary["city_routed"] = sum(v.tag == "vehicle" for v in ET.parse(city_routes).getroot())
    return summary
