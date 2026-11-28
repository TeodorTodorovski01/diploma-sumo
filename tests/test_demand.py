import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "centar"))

import demand


class DemandTests(unittest.TestCase):
    def test_gravity_matrix_keeps_zone_totals(self) -> None:
        productions, attractions = [100.0, 50.0, 10.0], [20.0, 120.0, 40.0]
        cost = [[0.5, 2.0, 5.0], [2.0, 0.5, 3.0], [5.0, 3.0, 0.5]]
        matrix = demand._furness(productions, attractions, cost, beta=0.3)
        for row, total in zip(matrix, productions):
            self.assertAlmostEqual(sum(row), total, places=6)
        scaled = [a * sum(productions) / sum(attractions) for a in attractions]
        for j, total in enumerate(scaled):
            self.assertAlmostEqual(sum(row[j] for row in matrix), total, places=6)

    def test_hourly_profile_covers_a_whole_day(self) -> None:
        self.assertAlmostEqual(demand.window_share(0, 24 * 3600), 1.0)
        self.assertAlmostEqual(
            demand.window_share(23.5, 3600),
            demand.window_share(23.5, 1800) + demand.window_share(0, 1800),
        )

    def test_zones_load_with_boundaries(self) -> None:
        zones = demand.load_zones()
        self.assertEqual(len(zones), 10)
        self.assertEqual(sum(zone["productions"] for zone in zones), 75547)
        self.assertTrue(all(len(zone["outer_ring"]) > 3 for zone in zones))


if __name__ == "__main__":
    unittest.main()
