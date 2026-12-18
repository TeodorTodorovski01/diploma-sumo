import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sumolib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
import bubble  # noqa: E402
from bubble import DynamicBubble, Stall, predicted_seconds, recovery_phase, yellow_state  # noqa: E402

# East-west route n0..n5 (signals n1..n4). Side streets: north of n1 through an unsignalised
# junction m1 (with a dead-end spur) to signal r1, then on to r1b; south of n2 to r2; r3 north
# of n3 is one-way into n3 (fed from q); north of n4 the street is 1400 m of unsignalised road before signal t.
NODES = """<nodes>
<node id="n0" x="-200" y="0"/><node id="n1" x="0" y="0" type="traffic_light"/>
<node id="n2" x="200" y="0" type="traffic_light"/><node id="n3" x="400" y="0" type="traffic_light"/>
<node id="n4" x="600" y="0" type="traffic_light"/><node id="n5" x="800" y="0"/>
<node id="m1" x="0" y="100"/><node id="sp" x="100" y="100"/>
<node id="r1" x="0" y="200" type="traffic_light"/><node id="r1b" x="0" y="400" type="traffic_light"/>
<node id="r2" x="200" y="-150" type="traffic_light"/><node id="r3" x="400" y="150" type="traffic_light"/><node id="q" x="400" y="300"/>
<node id="u1" x="600" y="700"/><node id="u2" x="600" y="1400"/><node id="t" x="600" y="1600" type="traffic_light"/>
</nodes>"""


def edges():
    both = [("n0", "n1"), ("n1", "n2"), ("n2", "n3"), ("n3", "n4"), ("n4", "n5"), ("n1", "m1"),
            ("m1", "sp"), ("m1", "r1"), ("r1", "r1b"), ("n2", "r2"), ("n3", "r3"), ("n4", "u1"), ("u1", "u2"), ("u2", "t")]
    rows = [(f"{a}{b}", a, b) for a, b in both] + [(f"{b}{a}", b, a) for a, b in both]
    rows = [r for r in rows if r[0] != "n3r3"] + [("qr3", "q", "r3")]  # r3: one-way, only toward n3
    return "<edges>" + "".join(f'<edge id="{i}" from="{a}" to="{b}" name="{"s" if "m1" in i or "r1" in i else i}"/>'
                               for i, a, b in rows) + "</edges>"


ROUTE = ["n0n1", "n1n2", "n2n3", "n3n4", "n4n5"]


class StreetPlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp()
        (Path(tmp) / "n.nod.xml").write_text(NODES)
        (Path(tmp) / "e.edg.xml").write_text(edges())
        subprocess.run([str(Path(sys.executable).parent / "netconvert"), "-n", f"{tmp}/n.nod.xml",
                        "-e", f"{tmp}/e.edg.xml", "-o", f"{tmp}/net.net.xml", "--no-warnings"],
                       check=True, capture_output=True)
        cls.net = sumolib.net.readNet(f"{tmp}/net.net.xml", withPrograms=True)

    def setUp(self):
        self.b = DynamicBubble(self.net, "amb")

    def test_window_is_three_signals_and_slides_after_a_pass(self):
        self.assertEqual(set(self.b.plan(ROUTE, 0, 3, 0)), {"n1", "n2", "n3"})
        self.assertEqual(set(self.b.plan(ROUTE, 1, 3, 0)), {"n2", "n3", "n4"})   # n1 passed
        self.assertEqual(set(self.b.plan(ROUTE, 3, 3, 0)), {"n4"})               # fewer near the end

    def test_signal_over_two_nodes_greens_both_route_approaches(self):
        self.b.tls_of_edge["n1n2"] = "n1"  # pretend n1 and n2 are one joined signal
        plan = self.b.plan(ROUTE, 0, 3, 0)
        self.assertEqual(set(plan), {"n1", "n3", "n4"})
        self.assertEqual(plan["n1"]["approach"], {"n0n1", "n1n2"})

    def test_ring_walk_skips_unsignalised_junctions_and_guards_the_length(self):
        plan = self.b.plan(ROUTE, 0, 3, 1)
        self.assertEqual({t for t, i in plan.items() if i["ring"] == 1}, {"r1", "r2", "r3", "n4"})  # n4: opposite carriageway
        self.assertEqual(plan["r1"]["from"], "m1r1")     # street from the route junction
        self.assertEqual(plan["r1"]["toward"], "r1m1")
        self.assertNotIn("t", self.b.plan(ROUTE, 2, 3, 3))  # 1400 m unsignalised: walk gives up
        self.assertNotIn("r1b", plan)

    def test_second_ring_walks_on_not_back(self):
        plan = self.b.plan(ROUTE, 0, 3, 2)
        self.assertEqual(plan["r1b"]["ring"], 2)
        self.assertEqual(plan["r1b"]["from"], "r1r1b")
        self.assertEqual({t for t in plan if plan[t]["ring"] == 2}, {"r1b"})

    def test_route_junction_shows_green_for_the_approach_only(self):
        plan = self.b.plan(ROUTE, 0, 3, 1)
        size = len(self.net.getTLSSecure("n1").getConnections()) and \
            max(c[2] for c in self.net.getTLSSecure("n1").getConnections()) + 1
        state, forced = self.b.target("n1", plan["n1"], size)
        self.assertIsNone(forced)
        green = {l for l, i, *_ in self.b.tls_links["n1"] if i == "n0n1"}
        self.assertEqual({i for i, c in enumerate(state) if c == "G"}, green)
        self.assertEqual(set(state), {"G", "r"})

    def test_ring_junction_green_away_from_the_route_red_toward_it(self):
        plan = self.b.plan(ROUTE, 0, 3, 1)
        size = max(c[2] for c in self.net.getTLSSecure("r1").getConnections()) + 1
        state, forced = self.b.target("r1", plan["r1"], size)
        green = {l for l, i, *_ in self.b.tls_links["r1"] if i == "m1r1"}
        self.assertEqual({i for i, c in enumerate(state) if c == "G"}, green)
        self.assertTrue(green)

    def test_one_way_toward_the_route_keeps_the_program_with_those_links_red(self):
        plan = self.b.plan(ROUTE, 0, 3, 1)
        self.assertIsNone(plan["r3"]["from"])
        state, forced = self.b.target("r3", plan["r3"], 4)
        self.assertIsNone(state)
        self.assertEqual(forced, {l for l, _i, out, _ in self.b.tls_links["r3"] if out == "r3n3"})
        self.assertTrue(forced)


class EscalationTest(unittest.TestCase):
    def test_levels_grow_every_ten_seconds_and_reset_after_the_pass(self):
        b = DynamicBubble(FakeNet(), "amb")
        self.assertEqual(b.escalate(0, False, "A"), (3, 1))
        self.assertEqual(b.escalate(10, True, "A"), (5, 2))   # stuck on a green
        self.assertEqual(b.escalate(15, True, "A"), (5, 2))
        self.assertEqual(b.escalate(20, True, "A"), (7, 3))
        self.assertEqual(b.escalate(30, True, "A"), (9, 4))
        self.assertEqual(b.escalate(31, False, "B"), (3, 1))  # passed A
        self.assertEqual([e[4] for e in b.events], [1, 2, 3, 0])


class FakeNet:
    def getTrafficLights(self):
        return []


class HelpersTest(unittest.TestCase):
    def test_yellow_only_for_greens_that_end(self):
        self.assertEqual(yellow_state("GGrr", "rGGr"), "yGrr")
        self.assertEqual(yellow_state("rrGG", "rrGG"), "rrGG")

    def test_predicted_seconds_counts_only_the_queue_left_after_the_lead(self):
        self.assertEqual(predicted_seconds(20.0, 0, lookahead=3), 20.0)
        self.assertAlmostEqual(predicted_seconds(20.0, 40, lookahead=3), 20.0 + 27.0)

    def test_stall_needs_a_full_window_without_progress(self):
        odometer = {"v": 0.0}
        real = bubble.traci.vehicle.getDistance
        bubble.traci.vehicle.getDistance = lambda _id: odometer["v"]
        try:
            stall = Stall("amb0")
            self.assertFalse(stall.update(0))
            self.assertTrue(stall.update(10))           # 0 m in 10 s
            odometer["v"] = 20.0
            self.assertFalse(stall.update(11))          # moved again
        finally:
            bubble.traci.vehicle.getDistance = real

    def test_recovery_serves_the_longest_wait_first(self):
        phases = ["GGrr", "yyrr", "rrGG", "rryy"]
        self.assertEqual(recovery_phase(phases, "GGrr", {0: 1, 1: 0, 2: 6, 3: 4}), 2)
        self.assertEqual(recovery_phase(phases, "GGrr", {0: 0, 2: 0}), 0)


if __name__ == "__main__":
    unittest.main()
