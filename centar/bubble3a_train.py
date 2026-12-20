"""Train bubble3a's net with an evolution strategy (OpenAI-ES: antithetic noise, per-seed centred ranks
averaged over the generation's seeds, Adam).
Design and reasons: docs/BUBBLE3A-DESIGN.md. Standalone and resumable: run it again with the same
--out and it continues where it stopped (state saved after every finished episode).

    setsid nohup venv/bin/python centar/bubble3a_train.py --out ~/diploma-sumo-runs/b3a_train \\
        --maps newcentar,newcentar_karposh --seeds 100-199 --par 6 --device auto </dev/null &

Each episode is one full SUMO run (scenario.py --controller bubble3a) scored against the
`regular` arm on the same map and seed (cached). Lower cost is better; see cost().
    --plot   write curve.png from curve.csv and stop
    --export copy the current centre weights to centar/bubble3a_weights.npz and stop
"""

import argparse
import concurrent.futures as cf
import csv
import glob
import json
import os
import pickle
import random
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bubble3a  # noqa: E402

AMB = "amb0"
# Reward (cost, lower is better): the ambulance must not stop, then no extra teleports, then the
# least disturbance. Weights keep that order for realistic ranges (docs/BUBBLE3A-DESIGN.md).
W_SLOW = 1000.0      # per second the ambulance drives slower than 1 m/s
W_STOP = 1000.0      # per stop (tripinfo waitingCount)
W_TELEPORT = 100.0   # per teleport more than the regular arm
W_TIMELOSS = 10.0    # per second of ambulance time loss
W_CARWAIT = 1.0      # per car-second of waiting more than the regular arm (common window)
NOT_ARRIVED = 1e7
# Scenario flags per map. Skopje-cut maps: the newskopje test settings (ns1/run.sh).
SKOPJE = ("--demand census --start-hour 8 --duration 3600 --ambulance-depart 900 --demand-scale 1.9 "
          "--car-rerouting 300 --stop-after-arrival 300 --car-routing-algorithm astar")
MAP_ARGS = {"centar": "--random-ambulance --car-rerouting 300 --stop-after-arrival 300 "
                      "--car-routing-algorithm astar"}  # old map: code smoke test only


# ---------- scoring ----------
def metrics(out: Path) -> dict:
    """Ambulance result, teleports and the cars' halting series from one run's output folder."""
    amb = next((t.attrib for _e, t in ET.iterparse(out / "tripinfo.xml") if t.tag == "tripinfo"
                and t.get("id") == AMB), None)
    depart = float(amb["depart"]) if amb else 0.0
    arrival = float(amb["arrival"]) if amb else -1.0
    halting = []
    for _e, el in ET.iterparse(out / "summary.xml"):
        if el.tag == "step":
            if float(el.get("time")) >= depart:
                halting.append(int(el.get("halting")))
            el.clear()
    slow = 0
    for _e, el in ET.iterparse(out / "amb_fcd.xml"):
        if el.tag == "timestep":
            t, v = float(el.get("time")), el.find("vehicle")
            if v is not None and v.get("id") == AMB and depart + 2 <= t and (arrival < 0 or t < arrival):
                slow += float(v.get("speed")) < bubble3a.SLOW
            el.clear()
    tp = ET.parse(out / "stats.xml").getroot().find("teleports")
    return {"arrived": arrival >= 0, "stops": int(amb["waitingCount"]) if amb else 0,
            "wait": float(amb["waitingTime"]) if amb else 0.0,
            "timeloss": float(amb["timeLoss"]) if amb else 0.0, "slow": slow,
            "teleports": int(tp.get("total")) if tp is not None else 0, "halting": halting}


def tiers(m: dict, base: dict) -> dict:
    n = min(len(m["halting"]), len(base["halting"]))  # common window: ambulance departure .. first end
    return {"stops": m["stops"], "wait": m["wait"], "slow": m["slow"],
            "extra_teleports": max(0, m["teleports"] - base["teleports"]),
            "timeloss": m["timeloss"],
            "extra_car_wait": sum(m["halting"][:n]) - sum(base["halting"][:n])}


def cost(m: dict, base: dict) -> float:
    if not m["arrived"]:
        return NOT_ARRIVED
    t = tiers(m, base)
    return (W_SLOW * t["slow"] + W_STOP * t["stops"] + W_TELEPORT * t["extra_teleports"]
            + W_TIMELOSS * t["timeloss"] + W_CARWAIT * t["extra_car_wait"])


# ---------- ES ----------
def centred_ranks(costs: np.ndarray) -> np.ndarray:
    """Lowest cost -> +0.5, highest -> -0.5 (robust to the huge NOT_ARRIVED value)."""
    costs = np.asarray(costs, dtype=float)
    r = np.empty(len(costs))
    r[np.argsort(costs, kind="stable")] = np.arange(len(costs))
    for v in np.unique(costs):  # equal costs share their mean rank (no luck from the sort order)
        r[costs == v] = r[costs == v].mean()
    return 0.5 - r / max(len(costs) - 1, 1)


def resolve_device(name: str):
    try:
        import torch
    except ImportError:
        return None, "numpy"
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch, name


def fitness(costs: np.ndarray) -> np.ndarray:
    """costs: candidates x seeds. Centred ranks within each seed, averaged over the seeds, so one
    jammy seed cannot dominate. Higher is better."""
    return np.mean([centred_ranks(costs[:, j]) for j in range(costs.shape[1])], axis=0)


def es_step(theta, noise, w, adam, sigma, lr, device="cpu"):
    """One OpenAI-ES update. noise: half x dim, candidates are +noise then -noise; w: fitness of
    those candidates (higher = better). Returns theta, adam."""
    torch, dev = resolve_device(device)
    w = np.asarray(w, dtype=float)
    half = len(noise)
    if torch is None:
        grad = (w[:half] - w[half:]) @ noise / (2 * half * sigma)
    else:  # same maths on the GPU when there is one
        grad = (torch.tensor(w[:half] - w[half:], device=dev) @ torch.tensor(noise, device=dev)
                / (2 * half * sigma)).cpu().numpy()
    m, v, k = adam
    k += 1
    m = 0.9 * m + 0.1 * grad
    v = 0.999 * v + 0.001 * grad ** 2
    step = lr * (m / (1 - 0.9 ** k)) / (np.sqrt(v / (1 - 0.999 ** k)) + 1e-8)
    return theta + step, (m, v, k)  # + because fitness rewards low cost


# ---------- episodes ----------
def too_hot(limit_c: float) -> bool:
    temps = []
    for f in glob.glob("/sys/class/hwmon/hwmon*/temp1_input"):
        try:
            temps.append(int(open(f).read()) / 1000)
        except (OSError, ValueError):
            pass
    return bool(temps) and max(temps) > limit_c


KEEP = {"log", "stats.xml", "signals.csv", "metrics.json", "control_cmd.json",
        "passenger.rou.xml", "ambulance.rou.xml"}  # regular runs keep their demand for the candidates


def bubble3a_command(regular: Path, weights: str | None, out: Path) -> dict:
    """The regular run's exact control.py call (same demand files) with bubble3a and new outputs."""
    spec = json.loads((regular / "control_cmd.json").read_text())
    cmd = [a for a in spec["cmd"] if a not in ("--no-preempt", "--preempt")] + \
        ["--preempt", "--bubble3a-weights", weights or "none"]
    for flag, value in (("--controller", "bubble3a"), ("--tripinfo-output", str(out / "tripinfo.xml")),
                        ("--route-pdf", str(out / "ambulance-route.pdf"))):
        cmd[cmd.index(flag) + 1] = value
    return {**spec, "cmd": cmd}


def run_episode(args, map_name: str, seed: int, arm: str, weights: str | None, out: Path) -> dict | None:
    """One SUMO run -> metrics (+ "rc"). The regular arm builds the demand through scenario.py; the
    bubble3a runs re-use it (demand is ~85% of a run's time). Crashes are recorded, never hidden."""
    done = out / "metrics.json"
    if done.exists() and done.stat().st_size:
        return json.loads(done.read_text())
    while too_hot(args.maxtemp):
        time.sleep(30)
    out.mkdir(parents=True, exist_ok=True)
    regular = out.parent.parent / "regular" / f"{map_name}_s{seed}"
    if arm == "regular":
        flags = (args.map_args.get(map_name) or MAP_ARGS.get(map_name) or SKOPJE).split()
        spec = {"cmd": [sys.executable, str(HERE / "scenario.py"), "--map", map_name, "--seed", str(seed),
                        "--accident-probability", "0", "--sumo-route", "--no-preempt", *flags,
                        "--output-dir", str(out)], "cwd": str(HERE), "env": {}}
    else:
        spec = bubble3a_command(regular, weights, out)
    with open(out / "log", "w") as log:
        rc = subprocess.run(spec["cmd"], cwd=spec["cwd"], env={**os.environ, **spec["env"]}, stdout=log,
                            stderr=subprocess.STDOUT, timeout=args.episode_timeout).returncode
    result = None
    if rc == 0:
        try:
            result = metrics(out)
        except (OSError, ET.ParseError, AttributeError, TypeError) as ex:
            print(f"unreadable output {out}: {ex}", flush=True)
    record = {"rc": rc, **(result or {})}
    for f in out.iterdir():
        if f.name not in KEEP or (arm != "regular" and f.suffix == ".xml" and "rou" in f.name):
            f.unlink() if f.is_file() else shutil.rmtree(f)  # disk: keep the small files
    done.write_text(json.dumps(record))
    return record


def parse_seeds(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def save(path: Path, state: dict):
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps(state))
    os.replace(tmp, path)


def plot(out: Path, dest: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = list(csv.DictReader(open(out / "curve.csv")))
    gens = [int(r["gen"]) for r in rows]
    fig, ax = plt.subplots(figsize=(7, 4))
    for key in ("centre_cost", "pop_median_cost", "shell_cost"):
        ax.plot(gens, [float(r[key]) for r in rows], label=key)
    ax.set_xlabel("generation"), ax.set_ylabel("cost (lower is better)"), ax.set_yscale("symlog")
    ax.legend(), fig.tight_layout()
    dest.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest / "curve.png", dpi=120)
    shutil.copy(out / "curve.csv", dest / "curve.csv")
    print(f"wrote {dest / 'curve.png'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True, help="work dir (state, episodes, curve.csv)")
    ap.add_argument("--maps", default="newcentar,newcentar_karposh", help="training maps, comma separated")
    ap.add_argument("--seeds", default="100-199", help="seed pool, e.g. 100-199 or 100,104,110-120")
    ap.add_argument("--map-args", type=json.loads, default={},
                    help='JSON {"map": "scenario flags"} to override the per-map flags')
    ap.add_argument("--seeds-per-gen", type=int, default=4, help="episodes per candidate per generation")
    ap.add_argument("--half-pop", type=int, default=8, help="antithetic pairs per generation")
    ap.add_argument("--gens", type=int, default=60)
    ap.add_argument("--sigma", type=float, default=0.2)
    ap.add_argument("--lr", type=float, default=0.03)
    ap.add_argument("--init-bias", type=float, default=-2.0, help="output bias of the first net (<0: rarely acts)")
    ap.add_argument("--par", type=int, default=6, help="SUMO runs at the same time")
    ap.add_argument("--device", default="auto", help="auto / cpu / cuda: where the ES update runs")
    ap.add_argument("--maxtemp", type=float, default=90.0, help="[C] wait while the CPU is hotter")
    ap.add_argument("--episode-timeout", type=float, default=3600)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--plot", type=Path, help="write curve.png + curve.csv to this folder and stop")
    ap.add_argument("--export", action="store_true", help="write the centre to centar/bubble3a_weights.npz")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    state_file = args.out / "state.pkl"
    if args.plot:
        return plot(args.out, args.plot)
    state = pickle.loads(state_file.read_bytes()) if state_file.exists() else None
    if args.export:
        np.savez(bubble3a.WEIGHTS, theta=state["theta"])
        return print(f"wrote {bubble3a.WEIGHTS} (generation {state['gen']})")
    _torch, device = resolve_device(args.device)
    print(f"bubble3a ES: {bubble3a.param_count()} weights, ES update on {device}", flush=True)
    if state is None:
        theta = bubble3a.init_theta(args.seed, args.init_bias)
        state = {"gen": 0, "theta": theta, "adam": (np.zeros_like(theta), np.zeros_like(theta), 0),
                 "crashes": 0}
    maps, pool = args.maps.split(","), parse_seeds(args.seeds)
    episodes = args.out / "episodes"
    pool_exec = cf.ThreadPoolExecutor(max_workers=args.par)
    curve = args.out / "curve.csv"
    if not curve.exists():
        curve.write_text("gen,time,centre_cost,pop_median_cost,pop_best_cost,shell_cost,crashes,"
                         "stops,slow,extra_teleports,timeloss,extra_car_wait,beat_shell_frac,centre_vs_shell\n")
    while state["gen"] < args.gens:
        g = state["gen"]
        rng = random.Random(args.seed * 100_003 + g)
        jobs = [(rng.choice(maps), rng.choice(pool)) for _ in range(args.seeds_per_gen)]
        noise = np.random.default_rng([args.seed, g]).standard_normal((args.half_pop, state["theta"].size))
        cands = [state["theta"]] + [state["theta"] + args.sigma * e for e in noise] + \
                [state["theta"] - args.sigma * e for e in noise]
        gdir = episodes / f"g{g:03d}"
        gdir.mkdir(parents=True, exist_ok=True)
        for k, th in enumerate(cands):
            np.savez(gdir / f"c{k:02d}.npz", theta=th)
        # Baselines (regular arm, and the shell alone for the curve) are cached per map and seed.
        work = {}
        for m, s in jobs:
            work[("regular", m, s)] = (m, s, "regular", None, episodes / "regular" / f"{m}_s{s}")
            work[("shell", m, s)] = (m, s, "bubble3a", "none", episodes / "shell" / f"{m}_s{s}")
            for k in range(len(cands)):
                work[(k, m, s)] = (m, s, "bubble3a", str(gdir / f"c{k:02d}.npz"), gdir / f"c{k:02d}_{m}_s{s}")
        res = {}
        for first in (True, False):  # regular runs build the demand the others re-use
            batch = {k: v for k, v in work.items() if (k[0] == "regular") == first
                     and (first or (res.get(("regular", k[1], k[2])) or {}).get("rc") == 0)}
            futures = {pool_exec.submit(run_episode, args, *v): key for key, v in batch.items()}
            for f in cf.as_completed(futures):
                res[futures[f]] = f.result()
        crashed = [k for k, r in res.items() if not r or r.get("rc") or not r.get("halting")]
        good = lambda key: key in res and key not in crashed
        state["crashes"] += len(crashed)
        for k in crashed:
            print(f"gen {g}: crashed run {k} rc={res[k] and res[k].get('rc')}", flush=True)

        def seed_cost(k, m, s):
            return cost(res[(k, m, s)], res[("regular", m, s)]) if good((k, m, s)) and good(("regular", m, s)) else None

        def mean_cost(k):
            vals = [c for c in (seed_cost(k, m, s) for m, s in jobs) if c is not None]
            return float(np.mean(vals)) if vals else None

        costs = [mean_cost(k) for k in range(len(cands))]
        shell = mean_cost("shell")
        # candidates x seeds; a crashed run counts as the worst of its seed; seeds without a baseline drop out
        cols = [[seed_cost(k, m, s) for k in range(1, len(cands))] for m, s in jobs]
        cols = [c for c in cols if any(v is not None for v in c)]
        mat = np.array([[max((v for v in c if v is not None)) if v is None else v for v in c]
                        for c in cols]).T
        pop = mat.mean(1) if len(cols) else np.full(len(cands) - 1, NOT_ARRIVED)
        if len(cols):
            state["theta"], state["adam"] = es_step(state["theta"], noise, fitness(mat), state["adam"],
                                                    args.sigma, args.lr, args.device)
        # candidate vs the shell (bubble3 alone), per seed
        beats, rel = [], []
        for m, s in jobs:
            sh = seed_cost("shell", m, s)
            if sh is None:
                continue
            beats += [v < sh for v in (seed_cost(k, m, s) for k in range(1, len(cands))) if v is not None]
            ce = seed_cost(0, m, s)
            if ce is not None:
                rel.append((ce - sh) / (abs(sh) + 1))
        beat = f"{np.mean(beats):.3f}" if beats else "nan"
        vs_shell = f"{np.mean(rel):.4f}" if rel else "nan"
        ok = [(m, s) for m, s in jobs if good((0, m, s)) and good(("regular", m, s))]
        t = {key: float(np.mean([tiers(res[(0, m, s)], res[("regular", m, s)])[key] for m, s in ok]))
             if ok else float("nan") for key in ("stops", "slow", "extra_teleports", "timeloss", "extra_car_wait")}
        with open(curve, "a") as f:
            f.write(f"{g},{time.time():.0f},{costs[0] if costs[0] is not None else 'nan'},"
                    f"{np.median(pop):.1f},{pop.min():.1f},{'nan' if shell is None else shell},{len(crashed)},"
                    + ",".join(f"{t[key]:.2f}" for key in t) + f",{beat},{vs_shell}\n")
        state["gen"] = g + 1
        save(state_file, state)
        np.savez(args.out / "centre.npz", theta=state["theta"])
        print(f"gen {g}: centre {costs[0]}, median {np.median(pop):.0f}, best {pop.min():.0f}, "
              f"shell {shell}, beat shell {beat}, centre vs shell {vs_shell}, crashes {len(crashed)}", flush=True)
    pool_exec.shutdown()
    print("done", flush=True)


if __name__ == "__main__":
    main()
