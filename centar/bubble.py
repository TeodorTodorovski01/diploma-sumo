"""Bubble: the signals around the ambulance's route show what the ambulance needs, always.
Spec (the user's words and the rules): docs/BUBBLE-SPEC.md.

Window: the next D signalised junctions on the remaining route (D = lookahead, default 3).
Rings: from every window junction, every street that is not on the route is followed to the
first signalised junction (ring 1); from those the same again (ring 2) ... W rings (W = depth).
Route junction: the route approach shows green, everything else red. Ring junction: the
approach that arrives from the junction nearer the route shows green, everything else red.
Every green that turns red shows YELLOW seconds of yellow first.
Stuck on a green for 10 s: D += 2, W += 1, and again every 10 s, until the signal is passed.
"""

import copy
import math

import traci

LOOKAHEAD = 3            # default window: signalised junctions ahead on the route
DEPTH = 1                # default rings around them
YELLOW = 3.0             # [s] yellow before a green turns red
WALK_LIMIT = 1000.0      # [m] implementation guard: a street walk gives up after this length
# Preemption (control.py) arms: the ambulance is not moving for ~10 s (GPS preemption patents),
# and a "max presence" safety timer; see docs/research/real-world.md, section 7.
STALL_SECONDS = 10.0     # [s] window for the no-progress check
STALL_METERS = 5.0       # [m] less than this driven in the window = stalled
MAX_PRESENCE = 120.0     # [s] longest takeover of any signal (fixed preemption only)
# predicted_seconds (--route-cost bubble)
HEADWAY = 2.0            # [s] per queued car to discharge
STARTUP = 2.0            # [s] start-up lost time
MARGIN = 5.0             # [s] act this much earlier than strictly needed


class Stall:
    """True while the ambulance drove less than STALL_METERS in the last STALL_SECONDS."""

    def __init__(self, ambulance_id: str):
        self.amb, self.samples = ambulance_id, []  # [(time, odometer)]
        self.stalled = False  # result of the last update()

    def update(self, now: float) -> bool:
        self.samples.append((now, traci.vehicle.getDistance(self.amb)))
        while len(self.samples) > 1 and self.samples[1][0] <= now - STALL_SECONDS:
            self.samples.pop(0)
        start, odo = self.samples[0]
        self.stalled = now - start >= STALL_SECONDS and self.samples[-1][1] - odo < STALL_METERS
        return self.stalled


def yellow_state(current: str, target: str) -> str:
    """Links green now but not in the target turn yellow; the rest keep their state."""
    return "".join(
        "y" if c in "Gg" and t not in "Gg" else c for c, t in zip(current, target))


def best_phase(phase_states: list[str], link_scores: dict[int, float]) -> str | None:
    """The green phase (no yellow) whose green links score highest."""
    candidates = [s for s in phase_states if "y" not in s.lower() and any(c in "Gg" for c in s)]
    if not candidates:
        return None
    return max(candidates, key=lambda s: sum(
        link_scores.get(i, 0.0) for i, c in enumerate(s) if c in "Gg"))


def recovery_phase(phase_states: list[str], current: str, waiting: dict[int, float]) -> int:
    """Program phase to hand a released signal back to. Like real controllers after a preemption,
    serve the movements with the most waiting cars first; with nobody waiting, resume the phase
    closest to what is showing."""
    target = best_phase(phase_states, waiting) if any(waiting.values()) else None
    if target is not None:
        return phase_states.index(target)
    overlap = [sum(a == b for a, b in zip(p, current)) for p in phase_states]
    return overlap.index(max(overlap))


D_MIN, D_MAX = 100.0, 800.0  # [m] clamp of the dynamic preemption distance (PD arm)
V_FRACTION = 0.7             # PD: assumed speed = max(current, this * lane speed limit)


def dynamic_distance(v: float, halting: int, d_min: float = D_MIN, d_max: float = D_MAX,
                     margin: float = MARGIN) -> float:
    """PD trigger distance [m]: ambulance at speed v must have the queue of `halting` cars
    discharged (yellow + start-up + headway per car) plus a margin by the time it arrives."""
    return min(d_max, max(d_min, v * (YELLOW + STARTUP + HEADWAY * halting + margin)))


def queue_seconds(halting: int) -> float:
    return STARTUP + HEADWAY * halting


def predicted_seconds(free_seconds: float, halting: int, lookahead: int = LOOKAHEAD) -> float:
    """Ambulance time over a road ending at a route signal. The bubble holds it green until the
    ambulance passes, from when the signal is among the next `lookahead`; the part of the queue
    it cannot clear in that lead time still waits.
    shortcut: lead = lookahead x this road's free time (assumes even signal spacing)."""
    return free_seconds + max(0.0, queue_seconds(halting) + MARGIN - lookahead * free_seconds)


def _heading(a, b) -> float:
    return math.atan2(b[1] - a[1], b[0] - a[0])


def _turn(into, out) -> float:
    """Absolute turn angle from the end of edge `into` to the start of edge `out`."""
    s_in, s_out = into.getShape(), out.getShape()
    d = _heading(s_out[0], s_out[1]) - _heading(s_in[-2], s_in[-1])
    return abs((d + math.pi) % (2 * math.pi) - math.pi)


def _continue(candidates, name):
    """Of the edges that continue a street, the one with the smallest turn (same name first)."""
    same = [(t, e) for t, e in candidates if name and e.getName() == name]
    return min(same or candidates, key=lambda c: c[0])[1] if candidates else None


class DynamicBubble:
    def __init__(self, net, ambulance_id: str, lookahead: int = LOOKAHEAD, depth: int = DEPTH,
                 events: list | None = None):
        if lookahead < 1 or depth < 0:
            raise ValueError("bubble lookahead must be >= 1 and depth >= 0")
        self.net, self.amb, self.lookahead, self.depth = net, ambulance_id, lookahead, depth
        self.tls_of_node: dict[str, str] = {}   # junction node -> its signal
        self.nodes_of_tls: dict[str, set] = {}  # signal -> its junction nodes
        self.tls_of_edge: dict[str, str] = {}   # approach edge -> signal at its end
        self.tls_links: dict[str, list] = {}    # tls -> [(link, in_edge, out_edge, in_lane)]
        for tls in net.getTrafficLights():
            for in_lane, out_lane, link in tls.getConnections():
                edge = in_lane.getEdge()
                self.tls_of_node[edge.getToNode().getID()] = tls.getID()
                self.nodes_of_tls.setdefault(tls.getID(), set()).add(edge.getToNode())
                self.tls_of_edge[edge.getID()] = tls.getID()
                self.tls_links.setdefault(tls.getID(), []).append(
                    (link, edge.getID(), out_lane.getEdge().getID(), in_lane.getID()))
        self.level, self.stuck_tls, self.level_since = 0, None, 0.0  # escalation
        self.stall = Stall(ambulance_id)
        self.active: dict[str, dict] = {}   # tls -> {program, phases, since, yellow_until, mode}
        self.releasing: dict[str, tuple] = {}  # tls -> (until, program, phase): yellow before handing back
        self.touched: set[str] = set()
        self.events = events if events is not None else []  # (time, tls, "bubble", event, seconds)
        self.hold_seconds = 0.0
        self.clear = None          # clearance.Clearance (--clearance), set by control.py
        self.skip_rings: set = set()  # signals that may not become rings (bubble4 R2)

    # ---------- plan ----------
    def _walk(self, start, forward: bool, blocked: set):
        """Follow a street from `start` (leaving a junction if forward, arriving at it if not)
        through unsignalised junctions to the first signal. Returns (tls, last edge) or None."""
        edge, length = start, 0.0
        while True:
            length += edge.getLength()
            node = edge.getToNode() if forward else edge.getFromNode()
            if node.getID() in self.tls_of_node:
                return self.tls_of_node[node.getID()], edge
            if length >= WALK_LIMIT:
                return None
            if forward:
                options = [(_turn(edge, e), e) for e in node.getOutgoing()
                           if e.getID() not in blocked and e.getToNode() != edge.getFromNode()]
            else:
                options = [(_turn(e, edge), e) for e in node.getIncoming()
                           if e.getID() not in blocked and e.getFromNode() != edge.getToNode()]
            edge = _continue(options, edge.getName())
            if edge is None:
                return None

    @staticmethod
    def _reverse(edge):
        back = [e for e in edge.getToNode().getOutgoing() if e.getToNode() == edge.getFromNode()]
        same = [e for e in back if e.getName() == edge.getName()]
        return (same or back or [None])[0]

    def plan(self, route: list, index: int, lookahead: int, depth: int):
        """{tls: {"ring": k, "approach": route edges | None, "from": edge | None, "toward": edge | None}}
        for the window (ring 0) and its rings, in the order of distance from the ambulance."""
        ahead = route[max(index, 0):]
        window: dict[str, dict] = {}
        prev = None
        for edge in ahead:
            tls = self.tls_of_edge.get(edge)
            if tls and tls == prev:  # one signal over several nodes: the inner route edge is an approach too
                window[tls]["approach"].add(edge)
            elif tls and tls not in window:  # a junction the route crosses twice: its next visit counts
                if len(window) == lookahead:
                    break
                window[tls] = {"ring": 0, "approach": {edge}, "from": None, "toward": None}
            prev = tls
        plan, blocked = dict(window), set(route)
        frontier = [(tls, set()) for tls in window]  # (junction, edges that lead back to its parent)
        for ring in range(1, depth + 1):
            found = []
            for tls, back in frontier:
                for node in self.nodes_of_tls[tls]:
                    streets = [(e, True) for e in node.getOutgoing()] + \
                              [(e, False) for e in node.getIncoming()]
                    for edge, forward in streets:
                        if edge.getID() in blocked or edge.getID() in back:
                            continue
                        hit = self._walk(edge, forward, blocked)
                        if hit is None or hit[0] in plan or hit[0] in self.skip_rings or any(hit[0] == f[0] for f in found):
                            continue
                        last = hit[1]
                        other = self._reverse(last)
                        toward, came = (other, last) if forward else (last, other)
                        found.append((hit[0], {"ring": ring, "approach": None, "parent": tls,
                                               "from": came and came.getID(),
                                               "toward": toward and toward.getID()}))
            plan.update(found)
            frontier = [(tls, {e for e in (info["from"], info["toward"]) if e})
                        for tls, info in found]
        return plan

    def target(self, tls: str, info: dict, size: int):
        """(state, forced): the state to show, or (None, links forced red) when only the links
        toward the parent can be forced because no approach comes from it."""
        links = self.tls_links[tls]
        green = info["approach"] if info["ring"] == 0 else {info["from"]}
        if info["ring"] and info["from"] is None:
            return None, {link for link, _in, out, _lane in links if out == info["toward"]}
        state = ["r"] * size
        for link, in_edge, _out, _lane in links:
            if in_edge in green:
                state[link] = "G"
        return "".join(state), None

    def escalate(self, now: float, stuck: bool, next_tls: str | None):
        """Window/rings grow while stuck; back to the defaults once the signal is passed."""
        if self.level and next_tls != self.stuck_tls:
            self.level, self.stuck_tls = 0, None
            self.events.append((now, "", "bubble", "escalate", 0))
        if stuck and (self.level == 0 or now - self.level_since >= STALL_SECONDS):
            self.level, self.stuck_tls, self.level_since = self.level + 1, next_tls, now
            self.events.append((now, "", "bubble", "escalate", self.level))
        return self.lookahead + 2 * self.level, self.depth + self.level

    # ---------- act ----------
    def _join(self, tls: str, ring: int, now: float):
        program = traci.trafficlight.getProgram(tls)
        logic = next(l for l in traci.trafficlight.getAllProgramLogics(tls) if l.programID == program)
        self.active[tls] = {"program": program, "logic": logic, "since": now,
                            "yellow_until": None, "mode": None}
        self.touched.add(tls)
        self.events.append((now, tls, "bubble", "join", ring))

    def _drive(self, tls: str, state: str | None, forced: set | None, now: float):
        """Show `state` (or the normal program with `forced` links red); greens that turn red
        pass through YELLOW seconds of yellow."""
        entry, mode = self.active[tls], (state, frozenset(forced or ()))
        if self.clear:
            return self._drive_clear(tls, entry, mode, state, forced, now)
        if entry["yellow_until"] is not None:
            if now < entry["yellow_until"]:
                return
            entry["yellow_until"] = None
        else:
            current = traci.trafficlight.getRedYellowGreenState(tls)
            if entry["mode"] == mode and (state is None or current == state):
                return
            want = state or "".join("r" if i in forced else c for i, c in enumerate(current))
            yellow = yellow_state(current, want)
            if yellow != current or state and "y" in current.lower():
                traci.trafficlight.setRedYellowGreenState(tls, yellow)
                entry["yellow_until"] = now + YELLOW
                return
        self._show(tls, entry, state, forced)
        entry["mode"] = mode

    def _show(self, tls: str, entry: dict, state: str | None, forced: set | None):
        if state is not None:
            traci.trafficlight.setRedYellowGreenState(tls, state)
        else:  # normal program, with the links toward the parent red in every phase
            logic = copy.deepcopy(entry["logic"])
            logic.programID = entry["program"] + "_bubble"
            for phase in logic.phases:
                phase.state = "".join("r" if i in forced else c for i, c in enumerate(phase.state))
            current = traci.trafficlight.getRedYellowGreenState(tls)
            traci.trafficlight.setProgramLogic(tls, logic)
            traci.trafficlight.setProgram(tls, logic.programID)
            traci.trafficlight.setPhase(tls, recovery_phase([p.state for p in logic.phases], current, {}))

    def _drive_clear(self, tls, entry, mode, state, forced, now):
        """--clearance: the same targets, reached through clearance.Clearance (min green,
        yellow, all-red, min hold) instead of the plain YELLOW wait."""
        if self.clear.busy(tls):
            return
        current = traci.trafficlight.getRedYellowGreenState(tls)
        if entry["mode"] == mode and (state is None or current == state):
            return
        want = state or "".join("r" if i in forced else c for i, c in enumerate(current))

        def final():
            self._show(tls, entry, state, forced)
            entry["mode"] = mode
        self.clear.request(tls, want, final, now, "TARGET" if state else "PROGRAM")

    def _leave(self, tls: str, now: float, force: bool = False):
        entry = self.active.pop(tls)
        phases = [p.state for p in entry["logic"].phases]
        current = traci.trafficlight.getRedYellowGreenState(tls)
        waiting = {link: traci.lane.getLastStepHaltingNumber(lane)
                   for link, _in, _out, lane in self.tls_links[tls]}
        phase = recovery_phase(phases, current, waiting)
        if self.clear:  # the signal stays in `releasing` until its sequence is over
            def final():
                traci.trafficlight.setProgram(tls, entry["program"])
                traci.trafficlight.setPhase(tls, phase)
            self.releasing[tls] = (None, entry["program"], phase)
            self.clear.request(tls, phases[phase], final, now, "RELEASE", queue=True, force=force)
            self.hold_seconds += now - entry["since"]
            self.events.append((now, tls, "bubble", "leave", now - entry["since"]))
            return
        yellow = yellow_state(current, phases[phase])
        if yellow != current or "y" in current.lower():
            # Greens that the resumed phase cuts get a yellow first; settle() hands the signal back.
            traci.trafficlight.setRedYellowGreenState(tls, yellow)
            self.releasing[tls] = (now + YELLOW, entry["program"], phase)
        else:
            traci.trafficlight.setProgram(tls, entry["program"])
            traci.trafficlight.setPhase(tls, phase)
        self.hold_seconds += now - entry["since"]
        self.events.append((now, tls, "bubble", "leave", now - entry["since"]))

    def settle(self, now: float):
        """Hand released signals back to their program once their yellow is over.
        Call every step, also after the ambulance has arrived."""
        for tls, (until, program, phase) in list(self.releasing.items()):
            if self.clear:
                if not self.clear.busy(tls):
                    del self.releasing[tls]
            elif now >= until:
                del self.releasing[tls]
                traci.trafficlight.setProgram(tls, program)
                traci.trafficlight.setPhase(tls, phase)

    def step(self, now: float):
        ahead = traci.vehicle.getNextTLS(self.amb)
        stuck = self.stall.update(now) and bool(ahead) and ahead[0][3] in "Gg"
        window, depth = self.escalate(now, stuck, ahead[0][0] if ahead else None)
        plan = self.plan(list(traci.vehicle.getRoute(self.amb)),
                         traci.vehicle.getRouteIndex(self.amb), window, depth)
        for tls in list(self.active):
            if tls not in plan:
                self._leave(tls, now)
        for tls, info in plan.items():
            if tls in self.releasing:
                continue
            if tls not in self.active:
                self._join(tls, info["ring"], now)
            state, forced = self.target(tls, info, len(traci.trafficlight.getRedYellowGreenState(tls)))
            self._drive(tls, state, forced, now)

    def release_all(self, now: float):
        for tls in list(self.active):
            self._leave(tls, now)

    def finish(self, now: float):
        self.release_all(now)
        self.releasing.clear()  # simulation is over: no yellow left to wait for
        print(f"bubble: {len(self.touched)} signals used, {self.hold_seconds:.0f} s held in total")
