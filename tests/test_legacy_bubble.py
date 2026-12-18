import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sumolib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
import legacy_bubble  # noqa: E402
from legacy_bubble import MIN_PREEMPT_S, LegacyBubble  # noqa: E402
from bubble import MARGIN, MAX_PRESENCE, queue_seconds  # noqa: E402

# East-west route n0..n4, signals n1 and n2, 200 m edges at 13.89 m/s (14.4 s each).
NODES = """<nodes><node id="n0" x="-200" y="0"/><node id="n1" x="0" y="0" type="traffic_light"/>
<node id="n2" x="200" y="0" type="traffic_light"/><node id="n3" x="400" y="0"/>
<node id="s" x="0" y="200"/></nodes>"""
EDGES = """<edges><edge id="a" from="n0" to="n1"/><edge id="b" from="n1" to="n2"/><edge id="c" from="n2" to="n3"/>
<edge id="x" from="s" to="n1"/></edges>"""
ROUTE = ["a", "b", "c"]


class Fake:
    """Replaces the traci calls LegacyBubble makes."""

    def __init__(self):
        self.halting, self.shown, self.log = {}, {}, []

    def logic(self, tls):
        """Program with one phase per approach edge: that edge's links green, the rest red."""
        from types import SimpleNamespace as NS
        n = self.size[tls]
        edges = sorted({e for _l, e, _o, _ln in self.links[tls]})
        return NS(programID="p", phases=[NS(state="".join(
            "G" if any(l == i and e == edge for l, e, _o, _ln in self.links[tls]) else "r"
            for i in range(n))) for edge in edges])

    def install(self):
        t = legacy_bubble.traci
        self.saved = (t.lane, t.trafficlight)
        fake = self

        class Lane:
            getLastStepHaltingNumber = staticmethod(lambda lane: fake.halting.get(lane, 0))

        class Light:
            getRedYellowGreenState = staticmethod(lambda tls: fake.shown.get(tls, "r" * fake.size[tls]))
            getProgram = staticmethod(lambda tls: "p")
            getAllProgramLogics = staticmethod(lambda tls: [fake.logic(tls)])

            @staticmethod
            def setRedYellowGreenState(tls, state):
                fake.shown[tls] = state
                fake.log.append((tls, state))

            setProgram = staticmethod(lambda tls, p: fake.log.append((tls, "program", p)))
            setPhase = staticmethod(lambda tls, ph: fake.log.append((tls, "phase", ph)))
        t.lane, t.trafficlight = Lane, Light

    def restore(self):
        legacy_bubble.traci.lane, legacy_bubble.traci.trafficlight = self.saved


class LegacyBubbleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp()
        (Path(tmp) / "n.nod.xml").write_text(NODES)
        (Path(tmp) / "e.edg.xml").write_text(EDGES)
        subprocess.run([str(Path(sys.executable).parent / "netconvert"), "-n", f"{tmp}/n.nod.xml",
                        "-e", f"{tmp}/e.edg.xml", "-o", f"{tmp}/net.net.xml", "--no-warnings"],
                       check=True, capture_output=True)
        cls.net = sumolib.net.readNet(f"{tmp}/net.net.xml", withPrograms=True)

    def setUp(self):
        self.b = LegacyBubble(self.net, "amb")
        self.fake = Fake()
        self.fake.links = self.b.tls_links
        self.fake.size = {t: max(l[0] for l in v) + 1 for t, v in self.b.tls_links.items()}
        self.fake.install()
        self.addCleanup(self.fake.restore)

    def ahead(self):
        return self.b.signals_ahead(ROUTE, 0, 200.0)

    def test_eta_is_free_flow_time_along_the_route(self):
        (t1, eta1, *_), (t2, eta2, *_) = self.ahead()
        self.assertEqual((t1, t2), ("n1", "n2"))
        edge = self.net.getEdge("b")
        self.assertAlmostEqual(eta2 - eta1, edge.getLength() / edge.getSpeed())

    def test_trigger_boundary_minimum_then_queue_lead(self):
        _tls, _eta, idx, links = self.ahead()[0]
        length = self.net.getEdge(ROUTE[idx]).getLength()
        self.assertTrue(self.b.called(MIN_PREEMPT_S, length, links))       # at the minimum: called
        self.assertFalse(self.b.called(MIN_PREEMPT_S + 1, length, links))  # no queue, beyond it: not
        lane = links[0][1]
        self.fake.halting[lane] = 10                                       # lead = 2 + 20 + 5 = 27 s < 30 s
        self.assertEqual(self.b.lead(links), queue_seconds(10) + MARGIN)
        self.fake.halting[lane] = 12                                       # lead = 31 s
        self.assertTrue(self.b.called(31.0, length, links))
        self.assertFalse(self.b.called(31.1, length, links))

    def test_queue_counts_only_the_ambulance_approach(self):
        _tls, _eta, _edge, links = self.ahead()[0]
        self.fake.halting["x_0"] = 50  # the side street into the same signal
        self.assertEqual(self.b.lead(links), queue_seconds(0) + MARGIN)

    def test_two_signals_called_at_once_and_held_until_passed(self):
        self._step(0.0, ROUTE, 0, 200.0)
        self.assertEqual(set(self.b.active), {"n1", "n2"})
        self.assertEqual([e[3] for e in self.b.events], ["start", "start"])
        self._step(5.0, ROUTE, 1, 100.0)  # n1 passed
        self.assertEqual(set(self.b.active), {"n2"})
        self.assertIn(self.b.events[-1][3], ("release",))

    def test_max_presence_releases_then_locks_out(self):
        self._step(0.0, ROUTE, 0, 200.0)
        self._step(MAX_PRESENCE, ROUTE, 0, 200.0)
        self.assertEqual(self.b.active, {})
        self.assertEqual({e[3] for e in self.b.events if e[3] != "start"}, {"release_max"})
        self._step(MAX_PRESENCE + 5, ROUTE, 0, 200.0)  # still ahead: no new call
        self.assertEqual(self.b.active, {})
        self._step(MAX_PRESENCE + 10, ROUTE, 2, 100.0)  # passed both: lockout cleared
        self.assertEqual(self.b.locked, {})

    def test_release_goes_through_yellow(self):
        self._step(0.0, ROUTE, 0, 200.0)
        for tls, entry in self.b.active.items():
            self.fake.shown[tls] = entry["state"]  # the preempt phase is showing
        self.fake.halting["x_0"] = 3  # cars wait on the side street: the exit phase serves them
        self.fake.log.clear()
        self._step(5.0, ROUTE, 2, 100.0)
        yellows = [e for e in self.fake.log if len(e) == 2 and "y" in e[1]]
        self.assertEqual([e[0] for e in yellows], ["n1"])  # the preempt green is cut: yellow first
        self.assertIn("n1", self.b.releasing)

    def _step(self, now, route, index, remaining):
        t = legacy_bubble.traci
        t.vehicle = type("V", (), {
            "getRoadID": staticmethod(lambda _a: route[index]),
            "getLanePosition": staticmethod(lambda _a: self.net.getEdge(route[index]).getLength() - remaining),
            "getRoute": staticmethod(lambda _a: route),
            "getRouteIndex": staticmethod(lambda _a: index)})
        self.b.step(now)


if __name__ == "__main__":
    unittest.main()
