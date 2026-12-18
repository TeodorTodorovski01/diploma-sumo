import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

import sumolib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
import bubble2  # noqa: E402
from bubble2 import Bubble2  # noqa: E402

# East-west route a,b,c (200 m each, 13.89 m/s); signals n1, n2; side street with signal s north of n1.
NODES = """<nodes><node id="n0" x="-200" y="0"/><node id="n1" x="0" y="0" type="traffic_light"/>
<node id="n2" x="200" y="0" type="traffic_light"/><node id="n3" x="400" y="0"/>
<node id="s" x="0" y="200" type="traffic_light"/><node id="s0" x="0" y="400"/>
<node id="s1" x="-100" y="200"/></nodes>"""
EDGES = """<edges><edge id="a" from="n0" to="n1"/><edge id="b" from="n1" to="n2"/><edge id="c" from="n2" to="n3"/>
<edge id="x" from="s" to="n1"/><edge id="y" from="n1" to="s"/><edge id="u" from="s0" to="s"/>
<edge id="v" from="s1" to="s"/></edges>"""
ROUTE = ["a", "b", "c"]


class Fake:
    def __init__(self, net):
        self.net, self.halting, self.log, self.shown = net, {}, [], {}
        self.road, self.pos, self.index, self.factor, self.top = "a", 0.0, 0, 1.0, 100.0

    def install(self, b):
        fake = self
        t = bubble2.traci
        self.saved = (t.vehicle, t.lane, t.trafficlight)
        t.vehicle = type("V", (), {
            "getSpeedFactor": staticmethod(lambda _a: fake.factor),
            "getMaxSpeed": staticmethod(lambda _a: fake.top),
            "getRoadID": staticmethod(lambda _a: fake.road),
            "getLanePosition": staticmethod(lambda _a: fake.pos),
            "getRoute": staticmethod(lambda _a: ROUTE),
            "getRouteIndex": staticmethod(lambda _a: fake.index),
            "getDistance": staticmethod(lambda _a: 0.0),  # never moves: stalled
            "getNextTLS": staticmethod(lambda _a: [("n1", 0, 10.0, fake.green)])})
        self.green = "G"
        size = {t_: max(l[0] for l in v) + 1 for t_, v in b.tls_links.items()}

        class Light:
            getRedYellowGreenState = staticmethod(lambda tls: fake.shown.get(tls, "r" * size[tls]))
            getProgram = staticmethod(lambda tls: "p")
            getAllProgramLogics = staticmethod(lambda tls: [NS(programID="p", phases=[NS(state="G" * size[tls])])])
            setProgram = staticmethod(lambda *a: None)
            setPhase = staticmethod(lambda *a: None)

            @staticmethod
            def setRedYellowGreenState(tls, state):
                fake.shown[tls] = state

        t.lane = type("L", (), {"getLastStepHaltingNumber": staticmethod(lambda lane: fake.halting.get(lane, 0))})
        t.trafficlight = Light

    def restore(self):
        t = bubble2.traci
        t.vehicle, t.lane, t.trafficlight = self.saved


class Bubble2Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp()
        (Path(tmp) / "n.nod.xml").write_text(NODES)
        (Path(tmp) / "e.edg.xml").write_text(EDGES)
        subprocess.run([str(Path(sys.executable).parent / "netconvert"), "-n", f"{tmp}/n.nod.xml",
                        "-e", f"{tmp}/e.edg.xml", "-o", f"{tmp}/net.net.xml", "--no-warnings"],
                       check=True, capture_output=True)
        cls.net = sumolib.net.readNet(f"{tmp}/net.net.xml", withPrograms=True)

    def make(self, lookahead=1, depth=1):
        self.b = Bubble2(self.net, "amb", lookahead, depth)
        self.fake = Fake(self.net)
        self.fake.install(self.b)
        self.addCleanup(self.fake.restore)
        return self.b

    def place(self, edge_index, pos):
        self.fake.index, self.fake.road, self.fake.pos = edge_index, ROUTE[edge_index], pos

    def test_eta_uses_max_speed_and_remaining_length(self):
        b = self.make()
        a, b_len = self.net.getEdge("a").getLength(), self.net.getEdge("b").getLength()
        self.place(0, a - 50.0)  # 50 m left on a, then all of b to n2
        speed = self.net.getEdge("a").getSpeed()
        self.assertAlmostEqual(b.eta_and_queue(ROUTE, 0, "n1")[0], 50 / speed)
        self.assertAlmostEqual(b.eta_and_queue(ROUTE, 0, "n2")[0], (50 + b_len) / speed)
        self.fake.factor = 1.5  # faster than the limit, but capped by the vType max
        self.fake.top = speed * 1.2
        self.assertAlmostEqual(b.eta_and_queue(ROUTE, 0, "n1")[0], 50 / (speed * 1.2))

    def test_need_grows_with_cars_on_every_edge_up_to_the_junction(self):
        b = self.make()
        self.place(0, 0.0)
        self.assertEqual(b.eta_and_queue(ROUTE, 0, "n2")[1], 0)
        self.fake.halting.update({"a_0": 2, "b_0": 3, "c_0": 9})  # c is behind n2: not counted
        cars = b.eta_and_queue(ROUTE, 0, "n2")[1]
        self.assertEqual(cars, 5)
        self.assertEqual(b.need(cars) - b.need(0), bubble2.HEADWAY * 5)
        self.assertEqual(b.need(0), bubble2.YELLOW + bubble2.STARTUP + bubble2.MARGIN)

    def test_join_exactly_when_eta_le_need_and_stays(self):
        b = self.make()
        a_len = self.net.getEdge("a").getLength()
        speed = self.net.getEdge("a").getSpeed()
        need = b.need(0)
        self.place(0, a_len - (need * speed + 1.0))  # eta = need + 1/speed: not yet
        b.step(0.0)
        self.assertEqual(b.active, {})
        self.place(0, a_len - need * speed)           # eta = need (to rounding): joins
        b.step(1.0)
        self.assertIn("n1", b.active)
        trig = [e for e in b.events if e[3] == "trigger"]
        self.assertEqual([e[1] for e in trig], ["n1"])
        self.assertAlmostEqual(trig[0][4], need, places=6)
        self.fake.halting.clear()
        self.place(0, 0.0)                            # eta grows to 14 s > need? it stays anyway
        b.step(2.0)
        self.assertIn("n1", b.active)

    def test_ring_follows_parent(self):
        b = self.make()
        a_len = self.net.getEdge("a").getLength()
        self.place(0, a_len - b.need(0) * self.net.getEdge("a").getSpeed())
        b.step(0.0)
        self.assertEqual(set(b.active), {"n1", "s"})
        self.place(1, 10.0)  # n1 passed
        b.step(1.0)
        self.assertNotIn("n1", b.active)
        self.assertNotIn("s", b.active)

    def test_escalation_joins_all_at_once(self):
        b = self.make()
        self.place(0, 0.0)  # far: nothing joins
        b.step(0.0)
        self.assertEqual(b.active, {})
        for t in range(1, 12):  # stalled on a green for > 10 s
            b.step(float(t))
        self.assertGreaterEqual(b.level, 1)
        self.assertTrue({"n1", "n2", "s"} <= set(b.active))


if __name__ == "__main__":
    unittest.main()
