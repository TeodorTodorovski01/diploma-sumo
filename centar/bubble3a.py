"""Bubble3a: a small graph neural net decides WHEN the signals around the ambulance's route act,
inside a bubble3 LSRTEQ safety shell. Design, reward and training: docs/BUBBLE3A-DESIGN.md.

Shell (rules, never learned): Bubble3 with all fixes (cap, stop-line escalation, ring red cap, 20 s
floor, ETA from speed, all-lane queue). Its plan (window, rings, R and L limits) is the net's only
playground, its just-in-time trigger is the backstop: the net can only take a route signal over
EARLIER, or gate a side signal inside the plan the shell allows. All-negative output = bubble3_LSRTEQ.
Net (learned, numpy, ~500 weights): per signal one logit from local features and 2 rounds of message
passing along the route chain and the side-signal links. Route signal: logit > 0 = take over now
(latched until passed). Side signal: logit > 0 = gate (changes at most every MIN_DWELL s).
"""

from pathlib import Path

import numpy as np
import traci

from bubble3 import Bubble3

LOOKAHEAD = 5            # scale of the "route order" feature
SPEED_FACTOR = 1.15      # ambulance top speed / speed limit (scenario.AMBULANCE_SPEED_FACTOR)
MIN_DWELL = 10.0         # [s] a side signal's gate changes at most this often
SLOW = 1.0               # [m/s] the ambulance is "stopped" below this
CAR_SPACE = 7.5          # [m] one car in a jam (downstream space feature)
FEATURES, HIDDEN, LAYERS = 13, 8, 2
WEIGHTS = Path(__file__).resolve().parent / "bubble3a_weights.npz"


# ---------- the net ----------
def shapes(features=FEATURES, hidden=HIDDEN, layers=LAYERS):
    out = [("enc_w", (features, hidden)), ("enc_b", (hidden,))]
    for k in range(layers):
        out += [(f"self{k}", (hidden, hidden)), (f"route{k}", (hidden, hidden)),
                (f"ring{k}", (hidden, hidden)), (f"b{k}", (hidden,))]
    return out + [("out_w", (hidden,)), ("out_b", (1,))]


def param_count() -> int:
    return sum(int(np.prod(s)) for _n, s in shapes())


def unpack(theta) -> dict:
    theta, p, i = np.asarray(theta, dtype=float).ravel(), {}, 0
    if theta.size != param_count():
        raise ValueError(f"bubble3a weights: {theta.size} values, the net needs {param_count()}")
    for name, shape in shapes():
        n = int(np.prod(shape))
        p[name], i = theta[i:i + n].reshape(shape), i + n
    return p


def init_theta(seed: int = 0, out_bias: float = -3.0) -> np.ndarray:
    """Small random weights; the output bias makes the untrained net never act (shell only)."""
    rng, parts = np.random.default_rng(seed), []
    for name, shape in shapes():
        if name == "out_b":
            parts.append(np.full(shape, out_bias))
        elif len(shape) == 1:
            parts.append(np.zeros(shape))
        else:
            parts.append(rng.normal(0, 1 / np.sqrt(shape[0]), shape))
    return np.concatenate([a.ravel() for a in parts])


def forward(p: dict, x, a_route, a_ring) -> np.ndarray:
    """x: nodes x FEATURES. a_route / a_ring: row-normalised adjacency (mean of neighbours).
    Returns one logit per node."""
    h = np.tanh(x @ p["enc_w"] + p["enc_b"])
    for k in range(LAYERS):
        h = np.tanh(h @ p[f"self{k}"] + a_route @ h @ p[f"route{k}"] + a_ring @ h @ p[f"ring{k}"]
                    + p[f"b{k}"])
    return h @ p["out_w"] + p["out_b"][0]


def adjacency(nodes: list, plan: dict):
    """Route chain (k <-> k+1) and side links (ring <-> parent), each row-normalised."""
    index, n = {t: i for i, t in enumerate(nodes)}, len(nodes)
    a_route, a_ring = np.zeros((n, n)), np.zeros((n, n))
    route = [t for t in nodes if plan[t]["ring"] == 0]
    for a, b in zip(route, route[1:]):
        a_route[index[a], index[b]] = a_route[index[b], index[a]] = 1
    for t in nodes:
        parent = plan[t].get("parent")
        if plan[t]["ring"] and parent in index:
            a_ring[index[t], index[parent]] = a_ring[index[parent], index[t]] = 1
    for a in (a_route, a_ring):
        rows = a.sum(1, keepdims=True)
        np.divide(a, rows, out=a, where=rows > 0)
    return a_route, a_ring


def load_theta(path):
    """None / "none" / a missing default file = shell only (no net)."""
    if path is None or str(path).lower() == "none":
        return None
    if not Path(path).exists() and Path(path) == WEIGHTS:
        print(f"bubble3a: no trained weights at {WEIGHTS}, running the safety shell only")
        return None
    return np.load(path)["theta"]


# ---------- the controller ----------
class Bubble3a(Bubble3):
    def __init__(self, net, ambulance_id: str, theta=None, lookahead=3, depth=1, events: list | None = None):
        super().__init__(net, ambulance_id, lookahead, depth, events, fixes="LSRTEQ")
        self.params = unpack(theta) if theta is not None else None
        self.lanes_in: dict[str, dict] = {}  # tls -> in_edge -> {lanes}
        for tls, links in self.tls_links.items():
            for _l, in_edge, _o, lane in links:
                self.lanes_in.setdefault(tls, {}).setdefault(in_edge, set()).add(lane)
        self.logits: dict[str, float] = {}
        self.side: dict[str, tuple] = {}  # side signal -> (gate on, since)
        self.slow_seconds = 0.0
        self._memo: dict[str, int] = {}

    # ---------- features ----------
    def _halting(self, lane: str) -> int:
        if lane not in self._memo:
            self._memo[lane] = traci.lane.getLastStepHaltingNumber(lane)
        return self._memo[lane]

    def _longest(self, lanes) -> int:
        return max((self._halting(l) for l in lanes), default=0)

    def _free(self, edge_id) -> float:
        """Free share of a road (1 = empty, 0 = full of jammed cars)."""
        if not edge_id or not self.net.hasEdge(edge_id):
            return 0.5
        edge = self.net.getEdge(edge_id)
        used = traci.edge.getLastStepVehicleNumber(edge_id) * CAR_SPACE
        return float(np.clip(1 - used / (edge.getLength() * edge.getLaneNumber()), 0, 1))

    def route_ahead(self, route: list, index: int, plan: dict) -> dict:
        """{route tls: (fastest eta [s], summed longest-lane queue, exit edge)} for the window."""
        road, wanted = traci.vehicle.getRoadID(self.amb), sum(v["ring"] == 0 for v in plan.values())
        out, eta, queue = {}, 0.0, 0
        for i in range(max(index, 0), len(route)):
            edge = self.net.getEdge(route[i])
            length = edge.getLength()
            if i == max(index, 0):  # the road it is on: what is left; on a junction: nothing
                length = length - traci.vehicle.getLanePosition(self.amb) if road == route[i] else 0.0
            eta += max(length, 0.0) / (edge.getSpeed() * SPEED_FACTOR)
            queue += self._longest(l.getID() for l in edge.getLanes())
            tls = self.tls_of_edge.get(route[i])
            if tls in plan and plan[tls]["ring"] == 0 and tls not in out:
                out[tls] = (eta, queue, route[i + 1] if i + 1 < len(route) else None)
                if len(out) == wanted:
                    break
        return out

    def features(self, nodes: list, plan: dict, ahead: dict, now: float) -> np.ndarray:
        speed = traci.vehicle.getSpeed(self.amb)
        order = {t: k for k, t in enumerate(t for t in nodes if plan[t]["ring"] == 0)}
        x = np.zeros((len(nodes), FEATURES))
        for i, tls in enumerate(nodes):
            info = plan[tls]
            route_tls = tls if info["ring"] == 0 else info.get("parent")
            eta, queue, exit_edge = ahead.get(route_tls, (120.0, 0, None))
            slack = eta - self.need(queue)
            green_in = info["approach"] if info["ring"] == 0 else {info["from"]}
            lanes = self.lanes_in[tls]
            mine = [l for e in green_in if e for l in lanes.get(e, ())]
            other = [l for e, ls in lanes.items() if e not in green_in for l in ls]
            state = traci.trafficlight.getRedYellowGreenState(tls)
            links = [l for l, e, _o, _ln in self.tls_links[tls] if e in green_in]
            green = sum(state[l] in "Gg" for l in links) / len(links) if links else 0.0
            x[i] = [info["ring"] == 0, info["ring"] > 0, order.get(route_tls, LOOKAHEAD) / LOOKAHEAD,
                    min(eta, 180) / 60, np.clip(slack / 30, -2, 4), self._longest(mine) / 10,
                    self._longest(other) / 10,
                    self._free(exit_edge if info["ring"] == 0 else info["toward"]),
                    tls in self.active, green,
                    np.clip(traci.trafficlight.getNextSwitch(tls) - now, 0, 120) / 60,
                    min(speed, 30) / 15, speed < SLOW]
        return x

    # ---------- act (the shell's hooks) ----------
    def gate(self, plan: dict, now: float) -> dict:
        """After the shell's R cap: score the plan with the net and keep the side gates' dwell."""
        plan = super().gate(plan, now)
        self._memo, self.logits = {}, {}
        if traci.vehicle.getSpeed(self.amb) < SLOW:
            self.slow_seconds += 1
        if self.params is not None and plan:
            route, index = list(traci.vehicle.getRoute(self.amb)), traci.vehicle.getRouteIndex(self.amb)
            nodes = list(plan)
            ahead = self.route_ahead(route, index, plan)
            out = forward(self.params, self.features(nodes, plan, ahead, now), *adjacency(nodes, plan))
            self.logits = dict(zip(nodes, map(float, out)))
        side = {}
        for tls, info in plan.items():
            if info["ring"]:
                on, since = self.side.get(tls, (False, -1e9))
                want = self.logits.get(tls, -1.0) > 0
                if want != on and now - since >= MIN_DWELL:
                    on, since = want, now
                side[tls] = (on, since)
        self.side = side
        return plan

    def early(self, tls: str) -> bool:
        if tls in self.side:
            return self.side[tls][0]
        return self.logits.get(tls, -1.0) > 0
