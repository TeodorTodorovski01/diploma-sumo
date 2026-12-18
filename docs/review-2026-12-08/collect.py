"""Collect every run under $S/out/TAG/ARM/sSEED into CSV tables for analysis.

    python3 collect.py OUT_DIR DEST_DIR [--edges]

Writes to DEST_DIR:
  runs.csv        one row per run: ambulance result, other cars, network totals, signals
  timeseries.csv  network state every 30 s: cars running/halting, mean speed and wait
  signals.csv     every signal action (fixed: extend/switch; bubble: start/release + hold)
  amb_trace.csv   ambulance position, speed and road every second
  edges.csv       (only with --edges) per road and 5-minute bin: speed, occupancy, density
TAG, ARM and SEED come from the folder names, so a tag like "ck_1.25" keeps the scale.
"""
import csv
import statistics as st
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

AMB = "amb0"


def stream(path, tag):
    """Yield elements named `tag` without holding the whole file in memory."""
    for _, el in ET.iterparse(path):
        if el.tag == tag:
            yield el
            el.clear()


def log_value(log, prefix):
    for line in log:
        if line.startswith(prefix):
            return line[len(prefix):].split()[0]
    return ""


def run_row(tag, arm, seed, d):
    amb, cars = None, []
    for t in stream(d / "tripinfo.xml", "tripinfo"):
        if t.get("id") == AMB:
            amb = dict(t.attrib)
        else:
            cars.append((float(t.get("arrival")), float(t.get("duration")),
                         float(t.get("timeLoss")), float(t.get("waitingTime"))))
    done = [c for c in cars if c[0] >= 0]
    loss = [c[2] for c in cars]
    stats = ET.parse(d / "stats.xml").getroot() if (d / "stats.xml").exists() else None
    get = lambda path, key: (stats.find(path).get(key) if stats is not None and stats.find(path) is not None else "")
    log = (d / "log").read_text(errors="replace").splitlines() if (d / "log").exists() else []
    bubble = next((l.split() for l in log if l.startswith("bubble:")), None)
    arrived = amb is not None and float(amb["arrival"]) >= 0
    return {
        "tag": tag, "arm": arm, "seed": seed,
        "amb_arrived": int(arrived),
        "amb_duration": amb["duration"] if arrived else "",
        "amb_timeLoss": amb["timeLoss"] if amb else "",
        "amb_waitingTime": amb["waitingTime"] if amb else "",
        "amb_waitingCount": amb["waitingCount"] if amb else "",
        "amb_routeLength": amb["routeLength"] if amb else "",
        "amb_depart": amb["depart"] if amb else "",
        "signals_on_route": log_value(log, "signals on route: "),
        "bubble_signals_used": bubble[1] if bubble else "",
        "bubble_hold_s": bubble[4] if bubble else "",
        "cars": len(cars), "cars_unfinished": len(cars) - len(done),
        "cars_mean_duration": round(st.mean(c[1] for c in done), 2) if done else "",
        "cars_mean_timeLoss": round(st.mean(loss), 2) if loss else "",
        "cars_median_timeLoss": round(st.median(loss), 2) if loss else "",
        "cars_total_timeLoss_h": round(sum(loss) / 3600, 2),
        "cars_mean_waitingTime": round(st.mean(c[3] for c in cars), 2) if cars else "",
        "veh_inserted": get("vehicles", "inserted"), "veh_waiting_to_insert": get("vehicles", "waiting"),
        "teleports": get("teleports", "total"), "teleports_jam": get("teleports", "jam"),
        "collisions": get("safety", "collisions"), "emergency_braking": get("safety", "emergencyBraking"),
        "net_mean_speed": get("vehicleTripStatistics", "speed"),
    }


def main():
    out, dest = Path(sys.argv[1]), Path(sys.argv[2])
    edges = "--edges" in sys.argv
    dest.mkdir(parents=True, exist_ok=True)
    runs = sorted(d for d in out.glob("*/*/s*") if (d / "tripinfo.xml").exists())
    files = {n: open(dest / f"{n}.csv", "w", newline="") for n in
             ["runs", "timeseries", "signals", "amb_trace"] + (["edges"] if edges else [])}
    writers = {}

    def write(name, row):
        if name not in writers:
            writers[name] = csv.DictWriter(files[name], fieldnames=list(row))
            writers[name].writeheader()
        writers[name].writerow(row)

    skipped = []
    for d in runs:
        tag, arm, seed = d.parent.parent.name, d.parent.name, int(d.name[1:])
        key = {"tag": tag, "arm": arm, "seed": seed}
        try:  # a run cut off mid-write (crash, power loss) has broken XML: skip it whole
            row = run_row(tag, arm, seed, d)
            for name in ("summary.xml", "amb_fcd.xml"):
                if (d / name).exists():
                    for _ in ET.iterparse(d / name):
                        pass
        except ET.ParseError:
            skipped.append(f"{tag}/{arm}/{d.name}")
            continue
        write("runs", row)
        if (d / "summary.xml").exists():
            for s in stream(d / "summary.xml", "step"):
                if float(s.get("time")) % 30 == 0:
                    write("timeseries", {**key, "time": s.get("time"), "running": s.get("running"),
                                         "halting": s.get("halting"), "meanSpeed": s.get("meanSpeed"),
                                         "meanWaitingTime": s.get("meanWaitingTime"),
                                         "waiting_to_insert": s.get("waiting")})
        if (d / "signals.csv").exists():
            with open(d / "signals.csv") as f:
                for r in csv.DictReader(f):
                    write("signals", {**key, **r})
        if (d / "amb_fcd.xml").exists():
            for ts in stream(d / "amb_fcd.xml", "timestep"):
                for v in ts.iter("vehicle"):
                    write("amb_trace", {**key, "time": ts.get("time"), "x": v.get("x"), "y": v.get("y"),
                                        "speed": v.get("speed"), "lane": v.get("lane")})
        if edges and (d / "edgedata.xml").exists():
            for iv in stream(d / "edgedata.xml", "interval"):
                for e in iv.iter("edge"):
                    write("edges", {**key, "begin": iv.get("begin"), "edge": e.get("id"),
                                    "speed": e.get("speed", ""), "occupancy": e.get("occupancy", ""),
                                    "density": e.get("density", ""), "waitingTime": e.get("waitingTime", ""),
                                    "entered": e.get("entered", "")})
    for f in files.values():
        f.close()
    print(f"{len(runs) - len(skipped)} runs -> {dest}")
    if skipped:
        print("skipped, broken files:", " ".join(skipped))


if __name__ == "__main__":
    main()
