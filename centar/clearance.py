"""Safe signal switching for every preempting arm (--clearance). Spec: docs/BUBBLE4-SPEC.md, R6.

A change of a signal's state goes HOLD (min green 5 s per link, min hold 8 s of the last target)
-> YELLOW (max(3 s, the program's own yellow)) -> ALLRED (max(2 s, the program's own all-red))
-> target. Nothing is skipped when no green has to turn red (target already green): then the
target is shown at once. Every state set here is logged to `log` as (time, tls, stage, state).
"""

import traci

MIN_GREEN = 5.0   # [s] a green may not be cut before it has shown this long
MIN_YELLOW = 3.0  # [s]
MIN_ALLRED = 2.0  # [s]
MIN_HOLD = 8.0    # [s] a shown target stays at least this long (unless force)


def cut_links(current: str, target: str) -> list[int]:
    """Links green now that the target does not keep green."""
    return [i for i, (c, t) in enumerate(zip(current, target)) if c in "Gg" and t not in "Gg"]


class Clearance:
    def __init__(self):
        self.log: list[tuple] = []          # (time, tls, stage, state) -> transitions.csv
        self.onset: dict[str, list] = {}    # tls -> per link: time its green began, or None
        self.native: dict[str, tuple] = {}  # tls -> (yellow, all-red) seconds of its own program
        self.moves: dict[str, dict] = {}    # tls -> the sequence in progress
        self.shown: dict[str, float] = {}   # tls -> time its last target was shown

    # ---------- observation ----------
    def observe(self, tls: str, now: float) -> str:
        """Update the per-link green onsets. The first sight of a signal (still on its own
        program) takes the onset from getSpentDuration, which TraCI resets on every state it sets."""
        state = traci.trafficlight.getRedYellowGreenState(tls)
        if tls not in self.onset:
            began = now - traci.trafficlight.getSpentDuration(tls)
            self.onset[tls] = [began if c in "Gg" else None for c in state]
            program = traci.trafficlight.getProgram(tls)
            logic = next((l for l in traci.trafficlight.getAllProgramLogics(tls)
                          if l.programID == program), None)
            phases = logic.phases if logic else []
            self.native[tls] = (
                max((p.duration for p in phases if "y" in p.state.lower()), default=0.0),
                max((p.duration for p in phases if not any(c in "GgyY" for c in p.state)), default=0.0))
        else:
            self.onset[tls] = [(old if old is not None else now) if c in "Gg" else None
                               for old, c in zip(self.onset[tls], state)]
        return state

    def yellow_seconds(self, tls: str) -> float:
        return max(MIN_YELLOW, self.native[tls][0])

    def allred_seconds(self, tls: str) -> float:
        return max(MIN_ALLRED, self.native[tls][1])

    def switch_time(self, tls: str, now: float) -> float:
        """Seconds from a take-over request until the target shows: wait for min green + yellow + all-red."""
        self.observe(tls, now)
        wait = max((MIN_GREEN - (now - t) for t in self.onset[tls] if t is not None), default=0.0)
        return max(0.0, wait) + self.yellow_seconds(tls) + self.allred_seconds(tls)

    # ---------- sequence ----------
    def busy(self, tls: str) -> bool:
        return tls in self.moves

    def request(self, tls: str, target: str, final, now: float, label: str = "TARGET",
                queue: bool = False, force: bool = False):
        """Start showing `target`; `final()` applies it once the sequence is over. A request
        while one runs is dropped, or (queue) runs right after it."""
        if tls in self.moves:
            if queue:
                self.moves[tls]["next"] = (target, final, label, force)
            return
        self.observe(tls, now)
        self.moves[tls] = {"target": target, "final": final, "label": label, "force": force,
                           "stage": "HOLD", "until": now}
        self._advance(tls, now)

    def tick(self, now: float):
        """Call every step: observe the signals seen so far, advance the sequences."""
        for tls in self.onset:
            self.observe(tls, now)
        for tls in list(self.moves):
            self._advance(tls, now)

    def _advance(self, tls: str, now: float):
        move = self.moves[tls]
        state = traci.trafficlight.getRedYellowGreenState(tls)
        if move["stage"] == "HOLD":
            cut = cut_links(state, move["target"])
            if cut or "y" in state.lower():
                if not move["force"] and now < self.shown.get(tls, -1e9) + MIN_HOLD:
                    return
                if any(now - self.onset[tls][i] < MIN_GREEN for i in cut):
                    return
                yellow = "".join("y" if i in cut else c for i, c in enumerate(state))
                self._set(tls, yellow, "YELLOW", now)
                move.update(stage="YELLOW", until=now + self.yellow_seconds(tls))
                return
            self._finish(tls, now)
        elif move["stage"] == "YELLOW" and now >= move["until"]:
            self._set(tls, "r" * len(state), "ALLRED", now)
            move.update(stage="ALLRED", until=now + self.allred_seconds(tls))
        elif move["stage"] == "ALLRED" and now >= move["until"]:
            self._finish(tls, now)

    def _finish(self, tls: str, now: float):
        move = self.moves.pop(tls)
        move["final"]()
        self.shown[tls] = now
        self.log.append((now, tls, move["label"], move["target"]))
        if "next" in move:
            target, final, label, force = move["next"]
            self.request(tls, target, final, now, label, force=force)

    def _set(self, tls: str, state: str, stage: str, now: float):
        traci.trafficlight.setRedYellowGreenState(tls, state)
        self.log.append((now, tls, stage, state))

    def write(self, path):
        with open(path, "w") as f:
            f.write("time,tls,stage,state\n")
            f.writelines(f"{t:g},{tls},{stage},{state}\n" for t, tls, stage, state in self.log)
