"""Independent tick walks for the net-sign check."""
import unittest
import numpy as np
from red_open_match_seconds import profit_signs


class MatchSecondsTest(unittest.TestCase):
    def test_return_to_high_can_reverse_win(self):
        p = np.array([[100, 110, 97, 98]])
        self.assertEqual(profit_signs(p, 10), {"win", "loss"})

    def test_later_high_forces_loss(self):
        p = np.array([[100, 110, 97, 98], [98, 111, 92, 93]])
        self.assertEqual(profit_signs(p, 10), {"loss"})

    def test_qualification_after_low_may_prevent_entry(self):
        self.assertEqual(profit_signs(np.array([[100, 110, 97, 108]]), 10), {"loss","no trade"})

    def test_gap_and_small_gross_win_after_fees(self):
        p = np.array([[100, 110, 100, 101], [98, 103, 96, 97.5]])
        self.assertEqual(profit_signs(p, 10), {"loss"})

    def test_known_paths_are_possible(self):
        rng = np.random.default_rng(16)
        for _ in range(1500):
            p = 100 + np.r_[0, rng.choice([-.25, .25], 95).cumsum()].reshape(8, 12)
            bars = np.column_stack((p[:, 0], p.max(axis=1), p.min(axis=1), p[:, -1]))
            peak = 100
            entered = False
            outcome = "no trade"
            for tick in p.ravel():
                if entered:
                    if tick >= peak:
                        outcome = "loss"
                        break
                else:
                    peak = max(peak, tick)
                    if peak >= 101 and tick <= 99.75:
                        entered = True
                        outcome = "win" if (tick - p[-1, -1])*2 > 1.02 else "loss"
            self.assertIn(outcome, profit_signs(bars, 1))


if __name__ == "__main__":
    unittest.main()
