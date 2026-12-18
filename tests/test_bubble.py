import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
from bubble import best_phase, predicted_seconds, queue_seconds, yellow_state  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
