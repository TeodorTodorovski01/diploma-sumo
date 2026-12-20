import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "centar"))
import bubble3a  # noqa: E402
import bubble3a_train as tr  # noqa: E402
from bubble3a import Bubble3a  # noqa: E402


def bare(logits=None, side=None):
    """A Bubble3a without a network: only the take-over state early() reads."""
    b = Bubble3a.__new__(Bubble3a)
    b.logits, b.side = logits or {}, side or {}
    return b


PLAN = {"r1": {"ring": 0, "approach": {"a"}}, "r2": {"ring": 0, "approach": {"b"}},
        "s1": {"ring": 1, "approach": None, "parent": "r1", "from": "x", "toward": "y"}}


class Net(unittest.TestCase):
    def test_pack_and_forward(self):
        theta = bubble3a.init_theta(0)
        self.assertEqual(theta.size, bubble3a.param_count())
        p = bubble3a.unpack(theta)
        nodes = list(PLAN)
        a_route, a_ring = bubble3a.adjacency(nodes, PLAN)
        np.testing.assert_allclose(a_route.sum(1), [1, 1, 0])  # r1<->r2 chain
        np.testing.assert_allclose(a_ring.sum(1), [1, 0, 1])   # s1<->r1
        out = bubble3a.forward(p, np.zeros((3, bubble3a.FEATURES)), a_route, a_ring)
        self.assertEqual(out.shape, (3,))
        self.assertTrue((out < 0).all())  # untrained net with bias -3 never acts
        with self.assertRaises(ValueError):
            bubble3a.unpack(theta[:-1])


class Shell(unittest.TestCase):
    def test_all_negative_net_takes_nothing_early(self):
        theta = bubble3a.init_theta(0)  # output bias -3: every logit negative
        p, nodes = bubble3a.unpack(theta), list(PLAN)
        out = bubble3a.forward(p, np.random.default_rng(0).random((3, bubble3a.FEATURES)),
                               *bubble3a.adjacency(nodes, PLAN))
        b = bare(dict(zip(nodes, map(float, out))))
        self.assertFalse(any(b.early(t) for t in nodes))
        self.assertTrue(bare({"r2": 1.0}).early("r2"))                    # route signal: early take-over
        self.assertTrue(bare({}, {"s1": (True, 0.0)}).early("s1"))        # side signal: gate on


class Reward(unittest.TestCase):
    base = {"arrived": True, "stops": 0, "wait": 0, "timeloss": 100, "slow": 0, "teleports": 3,
            "halting": [10, 10, 10]}

    def run_(self, **kw):
        return {**self.base, **kw}

    def test_order(self):
        c = lambda **kw: tr.cost(self.run_(**kw), self.base)
        self.assertGreater(c(slow=1, stops=1), c(teleports=20))            # a stop beats 17 teleports
        self.assertGreater(c(teleports=4), c(halting=[10, 10, 60]))        # a teleport beats 50 car-s
        self.assertEqual(c(teleports=0), c())                              # fewer teleports: no bonus
        self.assertLess(c(halting=[5, 5, 5, 99]), c())                     # common window, less waiting
        self.assertEqual(tr.cost(self.run_(arrived=False), self.base), tr.NOT_ARRIVED)

    def test_es_moves_toward_low_cost(self):
        theta = np.zeros(4)
        noise = np.eye(4)[:2]                      # pairs along x0 and x1
        target = np.array([1.0, -1.0, 0, 0])
        cands = [theta + 0.1 * e for e in noise] + [theta - 0.1 * e for e in noise]
        costs = np.array([[float(((c - target) ** 2).sum())] for c in cands])
        new, _ = tr.es_step(theta, noise, tr.fitness(costs), (np.zeros(4), np.zeros(4), 0), 0.1, 0.05, "cpu")
        self.assertGreater(new[0], 0)
        self.assertLess(new[1], 0)
        np.testing.assert_allclose(tr.centred_ranks(np.array([3.0, 1e7, 1.0])), [0, -0.5, 0.5])

    def test_fitness_ranks_per_seed(self):
        # seed 0 is jammy (1e6 scale) and ranks a>b>c; seed 1 ranks c>b>a: one seed cannot dominate
        costs = np.array([[1e6, 3.0], [3e6, 2.0], [9e6, 1.0]])
        np.testing.assert_allclose(tr.fitness(costs), [0.0, 0.0, 0.0], atol=1e-12)
        np.testing.assert_allclose(tr.centred_ranks(np.array([5.0, 5.0, 9.0])), [0.25, 0.25, -0.5])

    def test_bubble3a_command_reuses_regular_demand(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            reg, out = Path(d) / "regular", Path(d) / "g000" / "c01"
            reg.mkdir()
            (reg / "control_cmd.json").write_text(json.dumps({"cwd": "/m", "env": {"A": "1"}, "cmd": [
                "py", "control.py", "--passenger-routes", str(reg / "passenger.rou.xml"),
                "--tripinfo-output", str(reg / "tripinfo.xml"), "--route-pdf", "x.pdf",
                "--controller", "fixed", "--no-preempt"]}))
            spec = tr.bubble3a_command(reg, "w.npz", out)
        cmd = spec["cmd"]
        self.assertNotIn("--no-preempt", cmd)
        self.assertEqual(cmd[cmd.index("--controller") + 1], "bubble3a")
        self.assertEqual(cmd[cmd.index("--tripinfo-output") + 1], str(out / "tripinfo.xml"))
        self.assertEqual(cmd[cmd.index("--passenger-routes") + 1], str(reg / "passenger.rou.xml"))
        self.assertEqual(cmd[-3:], ["--preempt", "--bubble3a-weights", "w.npz"])
        self.assertEqual((spec["cwd"], spec["env"]), ("/m", {"A": "1"}))

    def test_seeds(self):
        self.assertEqual(tr.parse_seeds("100-102,110"), [100, 101, 102, 110])


if __name__ == "__main__":
    unittest.main()
