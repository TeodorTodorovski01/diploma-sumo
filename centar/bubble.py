"""Dynamic bubble: proactive clearing of the route corridor ahead of the ambulance.

Ring 1: the next `lookahead` signals on the ambulance's route. Rings 2..depth+1: signals
one more junction out each time, that drain the side exits or feed the cross streets;
a signal already used by an inner ring is skipped, and each ring pushes half as hard. Each active
signal shows the program phase that best moves cars off the corridor and holds back
cars entering it; the ambulance's own link always wins. A signal is activated when
the queue ahead would take longer to clear than the ambulance needs to get there. Route signals
hold until the ambulance has passed; outer rings give up after MAX_HOLD.
When the ambulance stops making progress (jam ahead), the bubble widens by one ring every
STALL_SECONDS (up to MAX_WIDEN) to drain the exits further out, and shrinks back once it moves.
No signal is held longer than MAX_PRESENCE (a real controller's "max presence" safety timer).
"""

import traci

LOOKAHEAD = 3            # default signals on the route: current, next, +1
DEPTH = 1                # default neighbour rings around the route junctions
RING_DECAY = 0.5         # each ring further out pushes half as hard
HEADWAY = 2.0            # [s] per queued car to discharge
STARTUP = 2.0            # [s] start-up lost time
MARGIN = 5.0             # [s] act this much earlier than strictly needed
ALWAYS_WITHIN = 120.0    # [m] always act this close to a route signal
YELLOW = 3.0             # [s] yellow before every switch
MAX_HOLD = 60.0          # [s] longest takeover of an outer-ring signal (route signals: until the ambulance passes)
COOLDOWN = 20.0          # [s] normal operation forced after MAX_HOLD
AMBULANCE_LINK = 1000.0  # score of the ambulance's own link
# Real systems drop the call when the vehicle shows no motion for ~10 s (GPS preemption
# patents) and have a "max presence" safety timer; see docs/research/real-world.md, section 7.
STALL_SECONDS = 10.0     # [s] window for the no-progress check
STALL_METERS = 5.0       # [m] less than this driven in the window = stalled
MAX_PRESENCE = 120.0     # [s] longest takeover of any signal, route signals too
MAX_WIDEN = 2            # extra rings the bubble may add while the ambulance is stalled
BLOCKER_QUEUE = 20       # cars followed ahead of a stalled ambulance to find the queue's front
BLOCKER_GAP = 20.0       # [m] a larger gap ends the queue


class Stall:
    """True while the ambulance drove less than STALL_METERS in the last STALL_SECONDS."""

    def __init__(self, ambulance_id: str):
        self.amb, self.samples = ambulance_id, []  # [(time, odometer)]

    def update(self, now: float) -> bool:
        self.samples.append((now, traci.vehicle.getDistance(self.amb)))
        while len(self.samples) > 1 and self.samples[1][0] <= now - STALL_SECONDS:
            self.samples.pop(0)
        start, odo = self.samples[0]
        return now - start >= STALL_SECONDS and self.samples[-1][1] - odo < STALL_METERS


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


def queue_seconds(halting: int) -> float:
    return STARTUP + HEADWAY * halting


def predicted_seconds(free_seconds: float, halting: int, lookahead: int = LOOKAHEAD) -> float:
    """Ambulance time over a road ending at a route signal. The bubble holds it green until the
    ambulance passes, from when the signal is among the next `lookahead`; the part of the queue
    it cannot clear in that lead time still waits.
    shortcut: lead = lookahead x this road's free time (assumes even signal spacing)."""
    return free_seconds + max(0.0, queue_seconds(halting) + MARGIN - lookahead * free_seconds)


class DynamicBubble:
    def __init__(self, net, ambulance_id: str, lookahead: int = LOOKAHEAD, depth: int = DEPTH,
                 events: list | None = None):
        if lookahead < 1 or depth < 0:
            raise ValueError("bubble lookahead must be >= 1 and depth >= 0")
        self.amb, self.lookahead, self.depth = ambulance_id, lookahead, depth
        # edge id -> [(tls, link, in_lane, out_lane)] for links leaving / entering that edge
        self.links_from: dict[str, list] = {}
        # Lanes discharge side by side, so an edge's queue is its longest lane, not the sum.
        self.edge_lanes = {e.getID(): [lane.getID() for lane in e.getLanes()] for e in net.getEdges()}
        self.links_into: dict[str, list] = {}
        self.tls_links: dict[str, list] = {}
        for tls in net.getTrafficLights():
            for in_lane, out_lane, link in tls.getConnections():
                item = (tls.getID(), link, in_lane.getID(), out_lane.getID())
                self.links_from.setdefault(in_lane.getEdge().getID(), []).append(item)
                self.links_into.setdefault(out_lane.getEdge().getID(), []).append(item)
                self.tls_links.setdefault(tls.getID(), []).append(item)
        self.active: dict[str, dict] = {}   # tls -> {program, since, yellow_until, target}
        self.cooldown: dict[str, float] = {}
        self.latched: set[str] = set()  # route signals called and not yet passed
        self.lockout: dict[str, float] = {}  # tls -> until: after MAX_PRESENCE, route signals too
        self.stall = Stall(ambulance_id)
        self.widen, self.widened_at = 0, 0.0  # extra rings while stalled
        self.blocker = None  # off-route signal the queue's front car waits at (while stalled)
        self.releasing: dict[str, tuple] = {}  # tls -> (until, program, phase): yellow before handing back
        self.ring1: set[str] = set()  # route signals wanted this step: no MAX_HOLD for them
        self.touched: set[str] = set()
        self.events = events if events is not None else []  # (time, tls, "bubble", event, seconds)
        self.hold_seconds = 0.0

    # ---------- plan ----------
    def _corridor(self):
        """Route edges ahead up to the edge after the last looked-ahead signal, plus the
        upcoming route signals as (tls, link, distance)."""
        route = traci.vehicle.getRoute(self.amb)
        index = traci.vehicle.getRouteIndex(self.amb)
        upcoming = traci.vehicle.getNextTLS(self.amb)[:self.lookahead]
        ahead = route[max(index, 0):]
        corridor, signals_seen = [], 0
        route_tls = {tls for tls, *_ in upcoming}
        for edge in ahead:
            corridor.append(edge)
            if signals_seen == len(upcoming):
                break  # this is the exit edge after the last signal
            if any(item[0] in route_tls for item in self.links_from.get(edge, [])):
                signals_seen += 1
        return corridor, upcoming

    def _blocker(self, route_tls: set[str]):
        """While the ambulance is stalled: if the front car of its queue waits at a signal that is
        not on the ambulance's route (it turns elsewhere), return (tls, link, road it waits to enter)."""
        head = self.amb
        for _ in range(BLOCKER_QUEUE):
            leader = traci.vehicle.getLeader(head, BLOCKER_GAP)
            if not leader or not leader[0]:
                break
            head = leader[0]
        if head == self.amb:
            return None
        ahead = traci.vehicle.getNextTLS(head)
        if not ahead or ahead[0][0] in route_tls:
            return None
        tls, link = ahead[0][0], ahead[0][1]
        out_edge = next((out.rsplit("_", 1)[0] for _t, i, _in, out in self.tls_links.get(tls, ()) if i == link), None)
        return (tls, link, out_edge) if out_edge else None

    def _wanted(self, now: float, stalled: bool = False):
        """Return {tls: link_scores} for the signals to take over this step."""
        corridor, upcoming = self._corridor()
        corridor_set = set(corridor)
        halting = traci.lane.getLastStepHaltingNumber
        speed = max(traci.vehicle.getAllowedSpeed(self.amb), 1.0)

        # How stuck: queued cars on the corridor up to each upcoming signal.
        wanted_ring1 = []
        for tls, link, distance, _state in upcoming:
            queue_ahead = 0
            for edge in corridor:
                queue_ahead += max((halting(lane) for lane in self.edge_lanes.get(edge, ())), default=0)
                if any(item[0] == tls for item in self.links_from.get(edge, [])):
                    break
            # Latched: once called, a route signal is held until the ambulance passes it (it leaves
            # `upcoming`), as real systems do; a draining queue must not release and retake it.
            if tls in self.latched or distance <= ALWAYS_WITHIN or \
                    distance / speed <= queue_seconds(queue_ahead) + MARGIN:
                wanted_ring1.append((tls, link))
        self.latched = {tls for tls, _ in wanted_ring1}

        scores: dict[str, dict[int, float]] = {}
        ring1 = self.ring1 = {tls for tls, _ in wanted_ring1}

        def add(tls, link, value):
            if now < self.lockout.get(tls, 0.0):
                return
            if tls in ring1 or now >= self.cooldown.get(tls, 0.0):
                scores.setdefault(tls, {})
                scores[tls][link] = scores[tls].get(link, 0.0) + value

        exits, feeders = set(), set()
        for tls, amb_link in wanted_ring1:
            add(tls, amb_link, AMBULANCE_LINK)
            for _tls, link, in_lane, out_lane in self.tls_links[tls]:
                in_edge, out_edge = in_lane.rsplit("_", 1)[0], out_lane.rsplit("_", 1)[0]
                weight = halting(in_lane) + 1
                if in_edge in corridor_set:
                    add(tls, link, 2 * weight)          # drain the corridor
                    if out_edge not in corridor_set:
                        exits.add(out_edge)
                elif out_edge in corridor_set:
                    add(tls, link, -weight)             # do not feed the corridor
                else:
                    feeders.add(in_edge)                # cross street through the junction
        # Outer rings: drain the exits further out and hold back the cross streets.
        # Clear the blocker: a stalled ambulance stuck behind a car that turns off the route gets
        # that car's signal too, and the road the car waits to enter is drained like a corridor exit.
        blocker = self._blocker({tls for tls, *_ in upcoming}) if stalled else None
        if blocker:
            add(blocker[0], blocker[1], AMBULANCE_LINK)
            exits.add(blocker[2])
            if blocker[0] != (self.blocker or ("",))[0]:
                self.events.append((now, blocker[0], "bubble", "blocker", 0.0))
        self.blocker = blocker
        used, seen_edges, factor = set(ring1) | ({blocker[0]} if blocker else set()), \
            corridor_set | exits | feeders, 1.0
        for _ring in range(self.depth + self.widen):
            ring_tls, next_exits, next_feeders = set(), set(), set()
            for edge in exits:
                for tls, link, in_lane, out_lane in self.links_from.get(edge, []):
                    if tls not in used:
                        add(tls, link, factor * (halting(in_lane) + 1))
                        ring_tls.add(tls)
                        next_exits.add(out_lane.rsplit("_", 1)[0])
            for edge in feeders:
                for tls, link, in_lane, _out in self.links_into.get(edge, []):
                    if tls not in used:
                        add(tls, link, -factor * (halting(in_lane) + 1))
                        ring_tls.add(tls)
                        next_feeders.add(in_lane.rsplit("_", 1)[0])
            used |= ring_tls
            exits, feeders = next_exits - seen_edges, next_feeders - seen_edges
            seen_edges |= exits | feeders
            factor *= RING_DECAY
        return scores

    # ---------- act ----------
    def _release(self, tls: str, now: float, cooldown: bool = False, event: str = ""):
        entry = self.active.pop(tls)
        current = traci.trafficlight.getRedYellowGreenState(tls)
        waiting = {link: traci.lane.getLastStepHaltingNumber(in_lane)
                   for _tls, link, in_lane, _out in self.tls_links[tls]}
        phase = recovery_phase(entry["phases"], current, waiting)
        yellow = yellow_state(current, entry["phases"][phase])
        if yellow != current or "y" in current.lower():
            # Greens that the resumed phase cuts get a yellow first; step() hands the signal back.
            traci.trafficlight.setRedYellowGreenState(tls, yellow)
            self.releasing[tls] = (now + YELLOW, entry["program"], phase)
        else:
            traci.trafficlight.setProgram(tls, entry["program"])
            traci.trafficlight.setPhase(tls, phase)
        self.hold_seconds += now - entry["since"]
        event = event or ("release_max" if cooldown else "release")
        self.events.append((now, tls, "bubble", event, now - entry["since"]))
        if cooldown:
            self.cooldown[tls] = now + COOLDOWN

    def settle(self, now: float):
        """Hand released signals back to their program once their yellow is over.
        Call every step, also after the ambulance has arrived."""
        for tls, (until, program, phase) in list(self.releasing.items()):
            if now >= until:
                del self.releasing[tls]
                traci.trafficlight.setProgram(tls, program)
                traci.trafficlight.setPhase(tls, phase)

    def step(self, now: float):
        stalled = self.stall.update(now)
        if stalled:  # jam ahead: widen the bubble to drain the exits further out
            if self.widen < MAX_WIDEN and now - self.widened_at >= STALL_SECONDS:
                self.widen, self.widened_at = self.widen + 1, now
                self.events.append((now, "", "bubble", "widen", self.depth + self.widen))
        elif self.widen:
            self.widen = 0  # moving again: extra rings are released below
            self.events.append((now, "", "bubble", "shrink", self.depth))
        scores = self._wanted(now, stalled)
        for tls in self.releasing:
            scores.pop(tls, None)
        for tls in list(self.active):
            if tls not in scores:
                self._release(tls, now)
            elif now - self.active[tls]["since"] >= MAX_PRESENCE:
                self._release(tls, now, event="release_presence")
                self.lockout[tls] = now + MAX_PRESENCE
                scores.pop(tls)
            elif tls not in self.ring1 and now - self.active[tls]["since"] >= MAX_HOLD:
                self._release(tls, now, cooldown=True)
                scores.pop(tls)
        for tls, link_scores in scores.items():
            entry = self.active.get(tls)
            if entry is None:
                program = traci.trafficlight.getProgram(tls)
                logic = next(l for l in traci.trafficlight.getAllProgramLogics(tls)
                             if l.programID == program)
                target = best_phase([p.state for p in logic.phases], link_scores)
                if target is None:
                    continue
                entry = self.active[tls] = {
                    "program": program, "since": now, "yellow_until": None,
                    "phases": [p.state for p in logic.phases], "target": target}
                self.touched.add(tls)
                self.events.append((now, tls, "bubble", "start", 0.0))
            current = traci.trafficlight.getRedYellowGreenState(tls)
            if entry["yellow_until"] is None:  # target is frozen while its yellow runs
                entry["target"] = best_phase(entry["phases"], link_scores) or entry["target"]
            if entry["yellow_until"] is not None:
                if now < entry["yellow_until"]:
                    continue
                entry["yellow_until"] = None
                traci.trafficlight.setRedYellowGreenState(tls, entry["target"])
            elif current != entry["target"]:
                yellow = yellow_state(current, entry["target"])
                if yellow != current or "y" in current.lower():  # also let a running yellow finish
                    traci.trafficlight.setRedYellowGreenState(tls, yellow)
                    entry["yellow_until"] = now + YELLOW
                else:
                    traci.trafficlight.setRedYellowGreenState(tls, entry["target"])

    def release_all(self, now: float):
        for tls in list(self.active):
            self._release(tls, now)

    def finish(self, now: float):
        self.release_all(now)
        self.releasing.clear()  # simulation is over: no yellow left to wait for
        print(f"bubble: {len(self.touched)} signals used, {self.hold_seconds:.0f} s held in total")
