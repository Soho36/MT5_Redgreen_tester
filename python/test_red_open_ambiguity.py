"""M1 ambiguity checks for fixed-stop M30 shorts."""
import unittest
import numpy as np

import red_open_ambiguity as a


class AmbiguityTest(unittest.TestCase):
    def test_rise_and_cross_can_change_eligibility(self):
        self.assertEqual(a.classify([[100, 110, 99, 104]], 10), ("rise_and_cross", 0))

    def test_repeat_after_qualifying_is_not_assumed_away(self):
        # Both one-turn OHLC paths would enter. Another visit to 110 after entry can stop it.
        self.assertEqual(a.classify([[100, 110, 98, 99]], 10)[0], "rise_and_cross")

    def test_different_peak_same_entry(self):
        self.assertEqual(a.classify([[100, 110, 100, 102], [102, 111, 99, 100]], 10)[0], "new_high")

    def test_equal_high_retouch_and_forced_stop(self):
        p = [[100, 110, 100, 102], [102, 110, 99, 100]]
        self.assertEqual(a.classify(p, 10)[0], "possible_retouch")
        p[1][-1] = 110
        self.assertEqual(a.classify(p, 10)[0], "forced_stop")

    def test_gap_at_first_quote_is_known(self):
        self.assertEqual(a.classify([[100, 110, 100, 102], [98, 115, 98, 114]], 10),
                         ("entry_at_open", 1))

    def test_later_clear_cross_cannot_replace_unknown_one(self):
        self.assertEqual(a.classify([[100, 110, 99, 105], [105, 105, 98, 102]], 10),
                         ("rise_and_cross", 0))

    def test_retained_entries_match_hidden_tick_walks(self):
        rng = np.random.default_rng(16)
        seen = 0
        for _ in range(1500):
            ticks = 100 + np.r_[0, rng.choice([-.25, .25], 95).cumsum()].reshape(8, 12)
            bars = np.column_stack((ticks[:, 0], ticks.max(axis=1), ticks.min(axis=1), ticks[:, -1]))
            reason, i = a.classify(bars, 1)
            if reason in a.AMBIGUOUS:
                continue
            prices = ticks.ravel()
            k = next((j for j, v in enumerate(prices) if v >= 101), len(prices))
            cross = next((j for j in range(k, len(prices)) if prices[j] <= 99.75), None)
            if cross is None:
                self.assertEqual(reason, "none")
                continue
            self.assertEqual(i, cross // 12)
            high = prices[:cross].max()
            hit = prices[cross:].max() >= high
            expected = (i, 99.75, high, hit, high if hit else prices[-1])
            for mode in ("high_first", "low_first"):
                row, = a.base.replay(a.base.path(bars, mode).ravel(), {"fixed": 1})
                self.assertEqual(a.signature(row), expected)
            seen += 1
        self.assertGreater(seen, 50)


if __name__ == "__main__":
    unittest.main()
