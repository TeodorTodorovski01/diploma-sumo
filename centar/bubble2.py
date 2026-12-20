"""Bubble2: the bubble with a just-in-time take-over. Spec: docs/BUBBLE2-SPEC.md.
Everything (window, rings, target states, yellow, release, escalation) is DynamicBubble's;
only the moment a signal joins differs: as late as the ambulance still passes without stopping,
plus a safety margin."""

import traci

from bubble import HEADWAY, MARGIN, STARTUP, YELLOW, DynamicBubble


class Bubble2(DynamicBubble):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.joined: set[str] = set()  # route junctions that have joined (they stay until passed)

    def eta_and_queue(self, route: list, index: int, tls: str):
        """(eta, queued cars) from the ambulance to the stop line of `tls`: the fastest possible
        arrival (speed limit x speedFactor, capped by the vType max speed), and the halting count
        of the longest lane of every route edge on the way (the last one included)."""
        factor = traci.vehicle.getSpeedFactor(self.amb)
        top = traci.vehicle.getMaxSpeed(self.amb)
        eta, cars, index = 0.0, 0, max(index, 0)
        for i in range(index, len(route)):
            edge = self.net.getEdge(route[i])
            length = edge.getLength()
            if i == index:
                length = 0.0 if traci.vehicle.getRoadID(self.amb).startswith(":") else \
                    max(0.0, length - traci.vehicle.getLanePosition(self.amb))
            eta += length / min(edge.getSpeed() * factor, top)
            longest = max(edge.getLanes(), key=lambda lane: lane.getLength())
            cars += traci.lane.getLastStepHaltingNumber(longest.getID())
            if self.tls_of_edge.get(route[i]) == tls:
                break
        return eta, cars

    @staticmethod
    def need(cars: int) -> float:
        """Seconds a route junction needs: yellow, queue discharge, safety margin."""
        return YELLOW + STARTUP + HEADWAY * cars + MARGIN

    def _root(self, plan: dict, tls: str) -> str:
        while plan[tls]["ring"]:
            tls = plan[tls]["parent"]
        return tls

    def is_stuck(self, now: float, ahead: list) -> bool:
        return self.stall.update(now) and bool(ahead) and ahead[0][3] in "Gg"

    def gate(self, plan: dict, now: float) -> dict:
        """Hook for subclasses: drop plan entries that may not be held now."""
        return plan

    def early(self, tls: str) -> bool:
        """Hook for subclasses: take this signal over now, before the just-in-time rule says so."""
        return False

    def step(self, now: float):
        ahead = traci.vehicle.getNextTLS(self.amb)
        stuck = self.is_stuck(now, ahead)
        window, depth = self.escalate(now, stuck, ahead[0][0] if ahead else None)
        route, index = list(traci.vehicle.getRoute(self.amb)), traci.vehicle.getRouteIndex(self.amb)
        plan = self.gate(self.plan(route, index, window, depth), now)
        self.joined &= set(plan)  # passed junctions drop out
        for tls, info in plan.items():
            if info["ring"] == 0 and tls not in self.joined:
                eta, cars = self.eta_and_queue(route, index, tls)
                if self.level or eta <= self.need(cars) or self.early(tls):
                    self.joined.add(tls)
                    self.events.append((now, tls, "bubble", "trigger", eta))
        # A ring junction follows its route junction; while stuck everything joins.
        plan = {t: i for t, i in plan.items()
                if self.level or self._root(plan, t) in self.joined or self.early(t)}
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
