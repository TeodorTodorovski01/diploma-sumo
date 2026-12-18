"""Legacy bubble: route-level signal preemption from published research and real systems only.
Spec and sources: docs/LEGACY-BUBBLE-SPEC.md. Same interface as DynamicBubble (it reuses its
yellow / takeover / hand-back code); only the choice of signals and of their state differs.

Every signal ahead on the route is called when the ambulance's free-flow ETA to its stop line is
within max(queue clearance time of the approach lanes, MIN_PREEMPT_S). A called signal shows the
program phase that serves the ambulance's link and most other traffic, until the ambulance has passed.
"""

import traci

from bubble import (DynamicBubble, MARGIN, MAX_PRESENCE, best_phase, queue_seconds)

MIN_PREEMPT_S = 30.0     # [s] Opticom GPS example "Minimum Preempt 30 s", US 6,243,026
CAR_SPACE = 7.5          # [m] one queued car (4.5 m + 3 m gap), only to skip far queue lookups
AMBULANCE_SCORE = 1e6    # outweighs any queue: the phase must serve the ambulance's link


class LegacyBubble(DynamicBubble):
    def __init__(self, net, ambulance_id: str, lookahead: int = 0, depth: int = 0,
                 events: list | None = None):
        super().__init__(net, ambulance_id, max(lookahead, 1), 0, events)  # no window, no rings
        self.locked: dict[str, int] = {}  # signal -> route index; past MAX_PRESENCE, no new call until passed

    # ---------- plan ----------
    def signals_ahead(self, route: list, index: int, first_remaining: float):
        """[(tls, eta, route index of the approach edge, [(link, lane)])] for the route signals ahead, nearest first.
        eta = free-flow seconds (edge length / speed limit) from the ambulance to the stop line."""
        out, seen, eta, prev = [], set(), 0.0, None
        for i in range(max(index, 0), len(route)):
            edge = self.net.getEdge(route[i])
            eta += (first_remaining if i == max(index, 0) else edge.getLength()) / edge.getSpeed()
            tls = self.tls_of_edge.get(route[i])
            nxt = route[i + 1] if i + 1 < len(route) else None
            links = [(l, lane) for l, ein, eout, lane in self.tls_links.get(tls, [])
                     if ein == route[i] and (nxt is None or eout == nxt)]
            if tls and tls == prev and out:  # one signal over several nodes: the inner route edge is an approach too
                out[-1][3].extend(links)
            elif tls and tls not in seen and links:  # a signal the route crosses twice: its next visit counts later
                seen.add(tls)
                out.append((tls, eta, i, links))
            prev = tls
        return out

    @staticmethod
    def lead(links: list) -> float:
        """Queue clearance time of the ambulance's approach lanes (the longest one)."""
        return queue_seconds(max(traci.lane.getLastStepHaltingNumber(lane) for _l, lane in links)) + MARGIN

    def called(self, eta: float, edge_length: float, links: list) -> bool:
        if eta <= MIN_PREEMPT_S:
            return True
        if eta > MIN_PREEMPT_S + queue_seconds(edge_length / CAR_SPACE) + MARGIN:
            return False  # even a full lane would be clear by then
        return eta <= self.lead(links)

    # ---------- act ----------
    def _join(self, tls: str, ring: int, now: float):
        super()._join(tls, ring, now)
        self.events[-1] = (now, tls, "legacy", "start", ring)

    def _leave(self, tls: str, now: float, event: str = "release"):
        super()._leave(tls, now)
        t, name, _c, _e, held = self.events[-1]
        self.events[-1] = (t, name, "legacy", event, held)

    def _call(self, tls: str, eta: float, idx: int, links: list, now: float):
        self._join(tls, round(eta), now)
        size = len(traci.trafficlight.getRedYellowGreenState(tls))
        score = {l: traci.lane.getLastStepHaltingNumber(lane) for l, _i, _o, lane in self.tls_links[tls]}
        for link, _lane in links:
            score[link] = score.get(link, 0) + AMBULANCE_SCORE
        phases = [p.state for p in self.active[tls]["logic"].phases if len(p.state) == size]
        self.active[tls]["state"], self.active[tls]["idx"] = best_phase(phases, score), idx

    def step(self, now: float):
        road = traci.vehicle.getRoadID(self.amb)
        edge = self.net.getEdge(road) if self.net.hasEdge(road) else None
        remaining = edge.getLength() - traci.vehicle.getLanePosition(self.amb) if edge else 0.0
        route, index = list(traci.vehicle.getRoute(self.amb)), traci.vehicle.getRouteIndex(self.amb)
        ahead = self.signals_ahead(route, index, max(remaining, 0.0))
        # Passed = the ambulance is beyond its approach edge. A signal the route crosses twice is
        # held for one visit at a time.
        self.locked = {t: i for t, i in self.locked.items() if i >= index}
        for tls, entry in list(self.active.items()):
            if entry["idx"] < index:
                self._leave(tls, now)
        for tls, eta, i, links in ahead:
            if tls in self.releasing or tls in self.locked:
                continue
            if tls in self.active:
                if now - self.active[tls]["since"] >= MAX_PRESENCE:
                    self._leave(tls, now, "release_max")
                    self.locked[tls] = i
                    continue
            elif self.called(eta, self.net.getEdge(route[i]).getLength(), links):
                self._call(tls, eta, i, links, now)
            else:
                continue
            if self.active[tls].get("state"):
                self._drive(tls, self.active[tls]["state"], None, now)
