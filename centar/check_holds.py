"""Invariants of a gen-4 run: check_holds.py RUN_DIR (exit 1 on a violation). Spec: docs/BUBBLE4-SPEC.md.
signals.csv: no bubble hold lasts longer than the cap (restarted by a promote event).
transitions.csv (--clearance runs): every YELLOW lasts >= 3 s and is followed by an ALLRED of >= 2 s;
a change from a shown TARGET that follows no ALLRED cuts no green. Not checkable offline: the 5 s min green."""

import csv
import sys
from pathlib import Path

CAP, SLACK = 120.0, 2.0  # bubble.MAX_PRESENCE and one step of tolerance
YELLOW, ALLRED = 3.0, 2.0  # clearance.MIN_YELLOW / MIN_ALLRED


def check(run: Path) -> list[str]:
    bad, rows = [], list(csv.DictReader(open(run / "signals.csv")))
    start, holds = {}, 0
    for r in rows:
        t, tls, ev = float(r["time"]), r["tls"], r["event"]
        if r["controller"] != "bubble":
            continue
        if ev in ("join", "promote"):
            start[tls] = t
        elif ev == "leave" and tls in start:
            holds += 1
            if t - start.pop(tls) > CAP + SLACK:
                bad.append(f"hold {tls} left at {t:g} s lasted over {CAP:g} s")
    print(f"{run}: {holds} bubble holds checked against the {CAP:g} s cap")
    trans = run / "transitions.csv"
    if not trans.exists():
        return bad
    last, n = {}, 0
    for r in csv.DictReader(open(trans)):
        t, tls, stage, state = float(r["time"]), r["tls"], r["stage"], r["state"]
        prev = last.get(tls)
        if prev:
            pt, pstage, pstate = prev
            if pstage == "YELLOW" and (stage != "ALLRED" or t - pt < YELLOW):
                bad.append(f"{tls}: YELLOW at {pt:g} s not followed by >= {YELLOW:g} s then ALLRED ({stage} at {t:g})")
            if pstage == "ALLRED" and (stage in ("YELLOW", "ALLRED") or t - pt < ALLRED):
                bad.append(f"{tls}: ALLRED at {pt:g} s lasted under {ALLRED:g} s or no target followed")
            if stage not in ("YELLOW", "ALLRED") and pstage == "TARGET":  # later states come from the program
                n += 1
                if any(c in "Gg" and s not in "Gg" for c, s in zip(pstate, state)):
                    bad.append(f"{tls}: green cut at {t:g} s without yellow and all-red")
        last[tls] = (t, stage, state)
    print(f"{run}: {len(last)} signals switched, {n} direct target changes checked")
    return bad


if __name__ == "__main__":
    problems = check(Path(sys.argv[1]))
    print("\n".join(problems) or "OK")
    sys.exit(1 if problems else 0)
