import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bubble3  # noqa: E402
from bubble3 import Bubble3  # noqa: E402
import test_bubble2 as T  # noqa: E402


class Bubble3Test(unittest.TestCase):
    setUpClass = classmethod(lambda cls: T.Bubble2Test.setUpClass.__func__(cls))
    place = T.Bubble2Test.place

    def make(self, lookahead=1, depth=1, fixes=""):
        self.b = Bubble3(self.net, "amb", lookahead, depth, None, fixes)
        self.fake = T.Fake(self.net)
        self.fake.install(self.b)
        self.addCleanup(self.fake.restore)
        return self.b

    def test_letters(self):
        self.assertEqual(Bubble3(self.net, "a", fixes="LSRTEQ").fixes, set("LSRTEQ"))
        with self.assertRaises(ValueError):
            Bubble3(self.net, "a", fixes="LX")

    def test_floor_of_need_only_with_T(self):
        self.assertEqual(self.make(fixes="").need(0), 10.0)
        self.assertEqual(self.make(fixes="T").need(0), bubble3.MIN_NEED)

    def test_level_cap_only_with_L(self):
        for fixes, top in (("", 4), ("L", bubble3.MAX_LEVEL)):
            b = self.make(fixes=fixes)
            for k in range(4):
                b.escalate(100.0 * k, True, "n1")
            self.assertEqual(b.level, top)

    def test_ring_released_after_hold_and_blocked(self):
        b = self.make(fixes="R")
        a_len = self.net.getEdge("a").getLength()
        self.fake.green = "r"  # not stuck
        self.place(0, a_len - 10.0)
        b.step(0.0)
        self.assertEqual(set(b.active), {"n1", "s"})
        b.step(bubble3.RING_HOLD + 1)
        self.assertEqual(set(b.active), {"n1"})  # ring s released, route n1 kept
        b.step(bubble3.RING_HOLD + 5)
        self.assertNotIn("s", b.active)          # still blocked
        b.step(2 * bubble3.RING_HOLD + 3)
        self.assertIn("s", b.active)


if __name__ == "__main__":
    unittest.main()
