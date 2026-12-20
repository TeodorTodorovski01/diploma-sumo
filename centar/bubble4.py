"""Bubble4: bubble3 (fixes LSRT always on) plus the hold-safety fixes P = R1-R5 of the gen-4 audit.
Spec: docs/BUBBLE4-SPEC.md. Bubble, bubble2 and bubble3 are not touched by any of this."""

import traci

from bubble import HEADWAY, MARGIN, MAX_PRESENCE, STARTUP, YELLOW
from bubble3 import MIN_NEED, Bubble3

HOLD_BLOCK = 60.0     # R1: [s] a signal released by a cap may not be taken again for this long ...
MOVE_FREE = 20.0      # R1: ... unless the ambulance has driven this far since the release [m]
STALL_RELEASE = 30.0  # R1: [s] continuous stall after which a route hold far ahead is released
STALL_FAR = 50.0      # R1: [m] "far ahead" = stop line at least this far
NEED_CAP = 40.0       # R5: [s] longest take-over lead


class Bubble4(Bubble3):
    def __init__(self, net, ambulance_id, lookahead=3, depth=1, events=None):
        super().__init__(net, ambulance_id, lookahead, depth, events, "LSRT")
        self.joined_by_level: set[str] = set()  # R4: joined only because the level was > 0
        self.blocked: dict[str, tuple] = {}     # R1: tls -> (until, odometer at the release)
        self.forced: set[str] = set()           # released by the cap: no min-hold wait
        self.prev_level, self.stall_since, self.now, self.dist = 0, None, 0.0, {}

    # ---------- R2 ----------
    def plan(self, route, index, lookahead, depth):
        """A signal the route still crosses is never a ring (its approach would be shown red)."""
        self.skip_rings = {self.tls_of_edge[e] for e in route[max(index, 0):] if e in self.tls_of_edge}
        return super().plan(route, index, lookahead, depth)

    # ---------- R5 ----------
    def eta_and_queue(self, route, index, tls):
        """(eta, cars): cars = halting cars on all lanes of the route edges after the previous route
        signal up to this signal's approach, i.e. only those this signal must clear."""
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
            owner = self.tls_of_edge.get(route[i])
            if owner and owner != tls:
                cars = 0  # that queue belongs to the signal before this one
                continue
            cars += sum(traci.lane.getLastStepHaltingNumber(lane.getID()) for lane in edge.getLanes())
            if owner == tls:
                break
        return eta, cars

    def need(self, cars, tls=None):
        """Take-over lead [s]: switching time (clearance: min-green wait + yellow + all-red; else
        YELLOW), start-up, queue discharge, margin; floor MIN_NEED (T), cap NEED_CAP."""
        lead = self.clear.switch_time(tls, self.now) if self.clear and tls else YELLOW
        return min(max(lead + STARTUP + HEADWAY * cars + MARGIN, MIN_NEED), NEED_CAP)

    # ---------- R1, R3 ----------
    def _join(self, tls, ring, now):
        super()._join(tls, ring, now)
        self.active[tls].update(origin=ring, cap_since=now)

    def gate(self, plan, now):
        plan = super().gate(plan, now)  # R: ring cap of bubble3
        odo = traci.vehicle.getDistance(self.amb)
        for tls, (until, odo0) in list(self.blocked.items()):
            if now >= until or odo - odo0 >= MOVE_FREE:
                del self.blocked[tls]
        drop = set()
        for tls, info in plan.items():
            entry = self.active.get(tls)
            if entry is None:
                continue
            if info["ring"] == 0 and entry["origin"]:  # R3: promoted ring = new route hold
                entry.update(origin=0, cap_since=now)
                self.events.append((now, tls, "bubble", "promote", 0))
            elif info["ring"] and not entry["origin"]:  # R3: a route hold never turns into a ring
                drop.add(tls)
            if now - entry["cap_since"] >= MAX_PRESENCE:  # R1: one cap for every hold
                self.blocked[tls] = (now + HOLD_BLOCK, odo)
                self.forced.add(tls)
                self.events.append((now, tls, "bubble", "cap", now - entry["cap_since"]))
            elif (not entry["origin"] and self.stall_since is not None
                  and now - self.stall_since >= STALL_RELEASE and self.dist.get(tls, 0.0) > STALL_FAR):
                self.blocked[tls] = (float("inf"), odo)  # R1: stall rule, until the ambulance moved
                self.events.append((now, tls, "bubble", "stall_release", now - entry["cap_since"]))
        plan = {t: i for t, i in plan.items() if t not in drop and t not in self.blocked}
        while orphans := [t for t, i in plan.items() if i["ring"] and i["parent"] not in plan]:
            for tls in orphans:
                del plan[tls]
        return plan

    # ---------- step ----------
    def step(self, now):
        self.now = now
        ahead = traci.vehicle.getNextTLS(self.amb)
        self.dist = {tls: dist for tls, _i, dist, _s in ahead}
        stuck = self.is_stuck(now, ahead)  # also updates self.stall
        stalled = self.stall.stalled
        self.stall_since = (now if self.stall_since is None else self.stall_since) if stalled else None
        window, depth = self.escalate(now, stuck, ahead[0][0] if ahead else None)
        if self.prev_level and not self.level:  # R4: escalation joins end with the escalation
            self.joined -= self.joined_by_level
            self.joined_by_level.clear()
        self.prev_level = self.level
        route, index = list(traci.vehicle.getRoute(self.amb)), traci.vehicle.getRouteIndex(self.amb)
        plan = self.gate(self.plan(route, index, window, depth), now)
        self.joined &= set(plan)
        self.joined_by_level &= self.joined
        for tls, info in plan.items():
            if info["ring"] == 0 and tls not in self.joined:
                eta, cars = self.eta_and_queue(route, index, tls)
                due = not stalled and eta <= self.need(cars, tls)  # R1: no new trigger while stalled
                if self.level or due:
                    self.joined.add(tls)
                    if not due:
                        self.joined_by_level.add(tls)
                    self.events.append((now, tls, "bubble", "trigger", eta))
        plan = {t: i for t, i in plan.items()
                if self.level or self._root(plan, t) in self.joined}
        for tls in list(self.active):
            if tls not in plan:
                self._leave(tls, now, tls in self.forced)
                self.forced.discard(tls)
        for tls, info in plan.items():
            if tls in self.releasing:
                continue
            if tls not in self.active:
                self._join(tls, info["ring"], now)
            state, forced = self.target(tls, info, len(traci.trafficlight.getRedYellowGreenState(tls)))
            self._drive(tls, state, forced, now)
