import unittest
from diagnostics import evaluate, segment, SCENARIOS
from app import demo


class TestDiagnostics(unittest.TestCase):
    def test_baseline(self):
        f = demo()
        self.assertEqual(len(f), 400)
        self.assertAlmostEqual(f.voltage_v.min(), 9.3072, places=4)
        self.assertAlmostEqual(f.ema_v.min(), 9.577, places=3)

    def test_threshold(self):
        self.assertIn("не ниже", evaluate(12.4, 10, 14)[1][0])
        self.assertIn("покоя ниже", evaluate(12.39, 10, 14)[1][0])

    def test_unknown_rest(self):
        self.assertIn("не оценён", evaluate(12, 10, 14, False)[1][0])

    def test_invalid(self):
        for v in [float("nan"), 14, -1]:
            with self.assertRaises(ValueError):
                evaluate(12, v, 14)

    def test_scenarios(self):
        for name, levels in SCENARIOS.items():
            f = demo(name)
            a,b,c = segment(f.time_s.to_numpy(), f.voltage_v.to_numpy(), 5, 6)
            self.assertAlmostEqual(a, levels[0], delta=.08)
            self.assertAlmostEqual(b, levels[1], delta=.3)
            self.assertAlmostEqual(c, levels[2], delta=.08)

    def test_window(self):
        f = demo()
        with self.assertRaises(ValueError):
            segment(f.time_s.to_numpy(), f.voltage_v.to_numpy(), 0, 6)

    def test_drop(self):
        self.assertAlmostEqual(evaluate(12.3,9.1,14.2)[0],3.2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
