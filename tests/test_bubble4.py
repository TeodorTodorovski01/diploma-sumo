import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

import sumolib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bubble4  # noqa: E402
import clearance  # noqa: E402
import test_bubble2 as T  # noqa: E402
from bubble4 import Bubble4  # noqa: E402
from clearance import Clearance  # noqa: E402

EDGES = T.EDGES.replace("</edges>", '<edge id="z" from="s" to="n2"/><edge id="w" from="n2" to="s"/></edges>')


class Bubble4Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):  # T's network plus a bypass s <-> n2, so n2 is a ring-2 candidate
        tmp = tempfile.mkdtemp()
        (Path(tmp) / "n.nod.xml").write_text(T.NODES)
        (Path(tmp) / "e.edg.xml").write_text(EDGES)
        subprocess.run([str(Path(sys.executable).parent / "netconvert"), "-n", f"{tmp}/n.nod.xml",
                        "-e", f"{tmp}/e.edg.xml", "-o", f"{tmp}/net.net.xml", "--no-warnings"],
                       check=True, capture_output=True)
        cls.net = sumolib.net.readNet(f"{tmp}/net.net.xml", withPrograms=True)

    place = T.Bubble2Test.place

    def make(self, lookahead=1, depth=1):
        self.b = Bubble4(self.net, "amb", lookahead, depth)
        self.fake = T.Fake(self.net)
        self.fake.install(self.b)
        self.addCleanup(self.fake.restore)
        self.odo, self.next = 0.0, [("n1", 0, 10.0, "r")]
        v = bubble4.traci.vehicle
        v.getSpeed = staticmethod(lambda _a: 0.0)
        v.getLeader = staticmethod(lambda _a, _d: None)
        v.getDistance = staticmethod(lambda _a: self.odo)
        v.getNextTLS = staticmethod(lambda _a: self.next)
        return self.b

    def near(self):  # close enough to n1 to be due
        self.place(0, self.net.getEdge("a").getLength() - 10.0)

    def test_r2_route_signal_is_never_a_ring(self):
        b = self.make(depth=2)
        self.assertEqual(b.plan(T.ROUTE, 0, 1, 2).keys() & {"n2"}, set())  # n2 is on the route
        b.skip_rings = set()
        self.assertIn("n2", Bubble4.__mro__[2].plan(b, T.ROUTE, 0, 1, 2))   # bubble3 would ring it

    def test_r1_cap_blocks_then_frees_after_movement(self):
        b = self.make()
        self.near()
        b.step(0.0)
        self.assertIn("n1", b.active)
        self.odo = 121.0  # drove all along: not stalled
        b.step(bubble4.MAX_PRESENCE + 1)
        self.assertNotIn("n1", b.active)
        self.assertIn("cap", [e[3] for e in b.events])
        self.odo = 130.0
        b.step(bubble4.MAX_PRESENCE + 10)  # blocked: 60 s and < 20 m
        self.assertNotIn("n1", b.active)
        self.odo = 145.0
        b.step(bubble4.MAX_PRESENCE + 25)  # moved 24 m: free again
        self.assertIn("n1", b.active)

    def test_r1_no_new_trigger_while_stalled(self):
        b = self.make()
        self.fake.factor = 0.5  # slow ambulance: eta to n1 beyond the take-over lead
        self.place(0, 0.0)
        b.step(0.0)
        b.step(5.0)
        self.near()
        b.step(10.0)  # odometer never moved for 10 s
        self.assertEqual(b.active, {})

    def test_r1_stall_releases_far_route_hold(self):
        b = self.make()
        self.near()
        b.step(0.0)
        b.stall_since, b.dist = 0.0, {"n1": 100.0}
        plan = b.gate({"n1": {"ring": 0}}, bubble4.STALL_RELEASE + 1)
        self.assertEqual(plan, {})
        self.assertEqual(b.blocked["n1"][0], float("inf"))

    def test_r3_promoted_ring_restarts_cap(self):
        b = self.make()
        b.active["s"] = {"since": 0.0, "origin": 1, "cap_since": 0.0}
        plan = b.gate({"s": {"ring": 0}}, 100.0)
        self.assertIn("s", plan)
        self.assertEqual((b.active["s"]["origin"], b.active["s"]["cap_since"]), (0, 100.0))
        self.assertIn("promote", [e[3] for e in b.events])

    def test_r4_escalation_joins_dropped_when_level_returns_to_0(self):
        b = self.make()
        self.fake.factor = 0.5
        self.place(0, 0.0)  # far: only the escalation can join
        self.next = [("n1", 0, 10.0, "G")]
        for t in (0.0, 5.0, 10.0):
            b.step(t)
        self.assertEqual(b.level, 1)
        self.assertEqual(b.joined_by_level, {"n1", "n2"})
        self.assertIn("n2", b.active)
        self.next = [("n2", 0, 10.0, "r")]  # n1 passed: level back to 0
        b.step(11.0)
        self.assertEqual((b.level, b.joined_by_level), (0, set()))
        self.assertEqual(b.active, {})

    def test_r5_need_is_local_and_capped(self):
        b = self.make()
        self.place(0, 0.0)
        self.assertEqual(b.need(0), bubble4.MIN_NEED)
        self.assertEqual(b.need(100), bubble4.NEED_CAP)
        self.fake.halting.update({"a_0": 2, "b_0": 3})
        self.assertEqual(b.eta_and_queue(T.ROUTE, 0, "n1")[1], 2)
        self.assertEqual(b.eta_and_queue(T.ROUTE, 0, "n2")[1], 3)  # a's queue is n1's business


class FakeLights:
    """traci.trafficlight for one 4-link signal: native yellow 4 s, all-red 1 s."""

    def __init__(self):
        self.state, self.spent, self.t = "GGrr", 10.0, 0.0
        self.program, self.phase = "p", None
        phases = [NS(state="GGrr", duration=20), NS(state="yyrr", duration=4),
                  NS(state="rrrr", duration=1), NS(state="rrGG", duration=20)]
        self.logic = [NS(programID="p", phases=phases)]

    def install(self):
        fake, t = self, clearance.traci
        self.saved = t.trafficlight
        t.trafficlight = type("L", (), {
            "getRedYellowGreenState": staticmethod(lambda _t: fake.state),
            "getSpentDuration": staticmethod(lambda _t: fake.spent),
            "getProgram": staticmethod(lambda _t: fake.program),
            "getAllProgramLogics": staticmethod(lambda _t: fake.logic),
            "setRedYellowGreenState": staticmethod(lambda _t, s: setattr(fake, "state", s)),
            "setProgram": staticmethod(lambda _t, p: setattr(fake, "program", p)),
            "setPhase": staticmethod(lambda _t, p: setattr(fake, "phase", p))})

    def restore(self):
        clearance.traci.trafficlight = self.saved


class ClearanceTest(unittest.TestCase):
    def setUp(self):
        self.lights, self.c = FakeLights(), Clearance()
        self.lights.install()
        self.addCleanup(self.lights.restore)

    def run_to(self, start, end):
        for t in range(start, end + 1):
            self.c.tick(float(t))

    def stages(self):
        return [(t, s, st) for t, _tls, s, st in self.c.log]

    def test_yellow_allred_then_target(self):
        self.c.request("x", "rrGG", lambda: setattr(self.lights, "state", "rrGG"), 0.0)
        self.run_to(1, 10)
        self.assertEqual(self.stages(), [(0.0, "YELLOW", "yyrr"), (4.0, "ALLRED", "rrrr"),
                                         (6.0, "TARGET", "rrGG")])  # native yellow 4 > 3; all-red max(2, 1)
        self.assertFalse(self.c.busy("x"))

    def test_min_green_waits(self):
        self.lights.spent = 2.0  # green shown for 2 s only
        self.c.request("x", "rrGG", lambda: None, 0.0)
        self.assertEqual(self.c.log, [])
        self.run_to(1, 4)
        self.assertEqual(self.stages()[0][:2], (3.0, "YELLOW"))  # 2 + 3 = 5 s of green

    def test_skip_when_target_already_green(self):
        self.c.request("x", "GGGG", lambda: setattr(self.lights, "state", "GGGG"), 0.0)
        self.assertEqual(self.stages(), [(0.0, "TARGET", "GGGG")])

    def test_min_hold_delays_next_cut(self):
        self.c.request("x", "GGGG", lambda: setattr(self.lights, "state", "GGGG"), 0.0)
        self.c.request("x", "rrGG", lambda: None, 2.0, "RELEASE")  # shown at 0: may change from 8 s
        self.run_to(3, 7)
        self.assertEqual(len(self.c.log), 1)
        self.run_to(8, 8)
        self.assertEqual(self.stages()[1][:2], (8.0, "YELLOW"))


if __name__ == "__main__":
    unittest.main()
