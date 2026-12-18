import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
import bubble  # noqa: E402
from bubble import Stall, best_phase, recovery_phase, predicted_seconds, queue_seconds, yellow_state  # noqa: E402


class DynamicBubbleTest(unittest.TestCase):
    def test_yellow_only_for_greens_that_end(self):
        self.assertEqual(yellow_state("GGrr", "rGGr"), "yGrr")
        self.assertEqual(yellow_state("rrGG", "rrGG"), "rrGG")

    def test_best_phase_prefers_ambulance_link_and_skips_yellow(self):
        phases = ["GGrr", "yyrr", "rrGG", "rryy"]
        self.assertEqual(best_phase(phases, {2: 1000, 0: 5}), "rrGG")
        self.assertEqual(best_phase(phases, {0: 3, 2: -1}), "GGrr")
        self.assertIsNone(best_phase(["yyrr"], {0: 1}))

    def test_queue_seconds_grows_with_queue(self):
        self.assertLess(queue_seconds(0), queue_seconds(10))

    def test_predicted_seconds_counts_only_the_queue_left_after_the_lead(self):
        self.assertEqual(predicted_seconds(20.0, 0, lookahead=3), 20.0)    # 7 s queue, 60 s lead
        self.assertEqual(predicted_seconds(20.0, 26, lookahead=3), 20.0)   # 2 + 52 + 5 = 59 s fits
        self.assertAlmostEqual(predicted_seconds(20.0, 40, lookahead=3),   # 87 s vs 60 s lead
                               20.0 + 27.0)
        self.assertGreater(predicted_seconds(20.0, 40, lookahead=1),
                           predicted_seconds(20.0, 40, lookahead=3))


    def test_stall_needs_a_full_window_without_progress(self):
        odometer = {"v": 0.0}
        real = bubble.traci.vehicle.getDistance
        bubble.traci.vehicle.getDistance = lambda _id: odometer["v"]
        try:
            stall = Stall("amb0")
            self.assertFalse(stall.update(0))           # window not full yet
            self.assertFalse(stall.update(5))
            self.assertTrue(stall.update(10))           # 0 m in 10 s
            odometer["v"] = 20.0
            self.assertFalse(stall.update(11))          # moved again
            for t in range(12, 21):
                self.assertFalse(stall.update(t))
            self.assertTrue(stall.update(21))           # 0 m since t=11
        finally:
            bubble.traci.vehicle.getDistance = real


    def test_recovery_serves_the_longest_wait_first(self):
        phases = ["GGrr", "yyrr", "rrGG", "rryy"]
        # Corridor (links 0-1) was held green; the cross street (links 2-3) has the queue.
        self.assertEqual(recovery_phase(phases, "GGrr", {0: 1, 1: 0, 2: 6, 3: 4}), 2)
        # Nobody waiting: resume what is showing, no needless switch.
        self.assertEqual(recovery_phase(phases, "GGrr", {0: 0, 2: 0}), 0)
        # Only yellow phases to choose from: fall back to the closest phase.
        self.assertEqual(recovery_phase(["yyrr", "rryy"], "rryy", {0: 3}), 1)


class FakeNet:
    def getTrafficLights(self):
        return []

    def getEdges(self):
        return []


class BlockerTest(unittest.TestCase):
    """Clear-the-blocker rule: the front car of a stalled ambulance's queue waits at an off-route signal."""

    def setUp(self):
        self.b = bubble.DynamicBubble(FakeNet(), "amb0")
        self.b.tls_links = {"T": [("T", 2, "side_0", "x_0"), ("T", 3, "in_0", "out_0")]}
        self.leaders = {"amb0": ("c1", 2.5), "c1": ("c2", 2.5), "c2": None}
        self.next = {"c2": [("T", 3, 7.0, "G")]}
        v = bubble.traci.vehicle
        self.saved = (v.getLeader, v.getNextTLS)
        v.getLeader = lambda vid, dist: self.leaders.get(vid)
        v.getNextTLS = lambda vid: self.next.get(vid, [])

    def tearDown(self):
        bubble.traci.vehicle.getLeader, bubble.traci.vehicle.getNextTLS = self.saved

    def test_front_car_at_off_route_signal(self):
        self.assertEqual(self.b._blocker({"R1", "R2"}), ("T", 3, "out"))

    def test_front_car_at_route_signal_is_normal_bubble_work(self):
        self.assertIsNone(self.b._blocker({"T"}))

    def test_no_queue(self):
        self.leaders["amb0"] = None
        self.assertIsNone(self.b._blocker({"R1"}))

if __name__ == "__main__":
    unittest.main()
