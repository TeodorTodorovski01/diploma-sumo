import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
from bubble import dynamic_distance  # noqa: E402


class DynamicDistance(unittest.TestCase):
    def test_formula_and_clamp(self):
        self.assertEqual(dynamic_distance(10, 0), 100.0)    # 10*(3+2+0+5)=100
        self.assertEqual(dynamic_distance(10, 5), 200.0)    # 10*(3+2+10+5)
        self.assertEqual(dynamic_distance(1, 0), 100.0)     # clamped up to D_MIN
        self.assertEqual(dynamic_distance(15, 40), 800.0)   # clamped down to D_MAX


if __name__ == "__main__":
    unittest.main()
