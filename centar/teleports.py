"""D (gen-4 audit R8): log teleports and flag ambulance stops that a teleport resolved.
Observation only: it never changes the simulation. Output: teleports.csv in the run dir."""

import traci

STOP_SPEED = 0.5   # [m/s] below this the ambulance is stopped
WITHIN_S = 15.0    # a stop ending at most this long after a teleport ...
WITHIN_M = 300.0   # ... of a vehicle at most this far ahead (route distance) is "teleport-resolved"


class TeleportLog:
    def __init__(self, net, amb: str):
        self.net, self.amb = net, amb
        self.teleports: list[tuple] = []  # (time, vehicle, edge, metres ahead of the ambulance or None)
        self.stops: list[tuple] = []      # (start, end)
        self.stop_start = None

    def _ahead(self, edge: str):
        route, i = traci.vehicle.getRoute(self.amb), traci.vehicle.getRouteIndex(self.amb)
        route = list(route[max(i, 0):])
        if edge not in route:
            return None
        j = route.index(edge)
        if j == 0:
            return 0.0
        first = self.net.getEdge(route[0]).getLength() - traci.vehicle.getLanePosition(self.amb)
        return max(0.0, first) + sum(self.net.getEdge(e).getLength() for e in route[1:j])

    def step(self, now: float, teleported: list, ambulance_present: bool):
        for veh in teleported:
            try:
                edge = traci.vehicle.getRoadID(veh)
            except traci.TraCIException:
                edge = ""
            ahead = 0.0 if veh == self.amb else (self._ahead(edge) if ambulance_present else None)
            self.teleports.append((now, veh, edge, ahead))
        stopped = ambulance_present and traci.vehicle.getSpeed(self.amb) < STOP_SPEED
        if stopped and self.stop_start is None:
            self.stop_start = now
        elif not stopped and self.stop_start is not None:
            self.stops.append((self.stop_start, now))
            self.stop_start = None

    def resolved(self, end: float) -> bool:
        return any(0.0 <= end - t <= WITHIN_S and ahead is not None and ahead <= WITHIN_M
                   for t, _veh, _edge, ahead in self.teleports)

    def write(self, path):
        with open(path, "w") as f:
            f.write("kind,t_start,t_end,vehicle,edge,metres_ahead,teleport_resolved\n")
            for t, veh, edge, ahead in self.teleports:
                f.write(f"teleport,{t:g},{t:g},{veh},{edge},{'' if ahead is None else f'{ahead:.0f}'},\n")
            for start, end in self.stops:
                f.write(f"stop,{start:g},{end:g},{self.amb},,,{int(self.resolved(end))}\n")
