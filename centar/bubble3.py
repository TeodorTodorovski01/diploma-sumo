"""Bubble3: bubble2 plus opt-in fixes, each a letter of `fixes`. Spec: docs/BUBBLE3-SPEC.md.
Without letters it behaves exactly like bubble2."""

import traci

from bubble2 import Bubble2

LETTERS = "LSRTEQ"
MAX_LEVEL = 2          # L: escalation cap (window +4, depth +2)
HALT_SPEED = 0.5       # S: [m/s] below this the ambulance counts as stopped
LEADER_GAP = 15.0      # S: [m] a vehicle this close ahead = the ambulance waits in a queue
STOP_LINE_DIST = 25.0  # S: [m] max distance to the next signal's stop line
REESCALATE_WAIT = 60.0  # S: [s] after the level fell to 0
RING_HOLD = 35.0       # R: [s] longest takeover of a ring junction ...
RING_BLOCK = 35.0      # R: ... and the time before it may be taken again
MIN_NEED = 20.0        # T: [s] floor of the take-over lead
SLOW_SPEED = 5.0       # E: [m/s] below this the current speed sets the ETA
ETA_CAP = 60.0         # E: [s] longest speed-based ETA


class Bubble3(Bubble2):
    def __init__(self, net, ambulance_id, lookahead=3, depth=1, events=None, fixes=""):
        super().__init__(net, ambulance_id, lookahead, depth, events)
        bad = set(fixes) - set(LETTERS)
        if bad:
            raise ValueError(f"unknown bubble3 fix letters {sorted(bad)}; use a subset of {LETTERS}")
        self.fixes = set(fixes)
        self.ring_blocked: dict[str, float] = {}  # R: ring tls -> time it may be taken again
        self.no_escalation_until = -1.0           # S

    # ---------- E, Q ----------
    def eta_and_queue(self, route, index, tls):
        factor = traci.vehicle.getSpeedFactor(self.amb)
        top = traci.vehicle.getMaxSpeed(self.amb)
        eta, cars, dist, index = 0.0, 0, 0.0, max(index, 0)
        for i in range(index, len(route)):
            edge = self.net.getEdge(route[i])
            length = edge.getLength()
            if i == index:
                length = 0.0 if traci.vehicle.getRoadID(self.amb).startswith(":") else \
                    max(0.0, length - traci.vehicle.getLanePosition(self.amb))
            eta += length / min(edge.getSpeed() * factor, top)
            dist += length
            lanes = edge.getLanes() if "Q" in self.fixes else \
                [max(edge.getLanes(), key=lambda lane: lane.getLength())]
            cars += sum(traci.lane.getLastStepHaltingNumber(lane.getID()) for lane in lanes)
            if self.tls_of_edge.get(route[i]) == tls:
                break
        if "E" in self.fixes:
            speed = traci.vehicle.getSpeed(self.amb)
            if speed < SLOW_SPEED:
                eta = max(eta, min(dist / max(speed, 1.0), ETA_CAP))
        return eta, cars

    # ---------- T ----------
    def need(self, cars: int) -> float:
        need = super().need(cars)
        return max(need, MIN_NEED) if "T" in self.fixes else need

    # ---------- L, S ----------
    def is_stuck(self, now, ahead):
        stuck = super().is_stuck(now, ahead)  # also feeds the stall samples
        if "S" not in self.fixes or not stuck:
            return stuck
        _tls, _i, dist, _state = ahead[0]  # (the green check is already in super)
        return (now >= self.no_escalation_until and dist < STOP_LINE_DIST
                and traci.vehicle.getSpeed(self.amb) < HALT_SPEED
                and not traci.vehicle.getLeader(self.amb, LEADER_GAP))

    def escalate(self, now, stuck, next_tls):
        before = self.level
        if "L" in self.fixes and stuck and self.level >= MAX_LEVEL and next_tls == self.stuck_tls:
            stuck = False  # capped: neither grows nor resets
        window, depth = super().escalate(now, stuck, next_tls)
        if before and not self.level:
            self.no_escalation_until = now + REESCALATE_WAIT
        return window, depth

    # ---------- R ----------
    def gate(self, plan, now):
        if "R" not in self.fixes:
            return plan
        for tls, info in plan.items():
            if info["ring"] and tls in self.active and now - self.active[tls]["since"] >= RING_HOLD:
                self.ring_blocked[tls] = now + RING_BLOCK
        return {t: i for t, i in plan.items()
                if not (i["ring"] and self.ring_blocked.get(t, -1.0) > now)}
