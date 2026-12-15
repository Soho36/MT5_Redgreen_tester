"""Independent checks for red_open_short. All prices are index points."""
import unittest

import numpy as np

from red_open_short import WINDOW, prior_mean, replay


class RedOpenTest(unittest.TestCase):
    def test_requires_rise_then_cross(self):
        for p in ([100, 99, 101, 100], [100, 99, 100.75, 99], [100, 100, 99, 98]):
            self.assertEqual(list(replay(p, {"a": 1})), [])

    def test_second_rise_and_stop_freeze(self):
        p = [100, 101, 99, 100, 100, 105, 99, 100, 100, 107, 90, 92]
        small, big = replay(p, {"a": 1, "b": 5})
        self.assertEqual(small[3:10], (101, 0, 99.75, False, True, False, 101))
        self.assertEqual(big[3:10], (105, 1, 99.75, True, True, False, 105))

    def test_target_on_entry_leg_then_rebound(self):
        row, = replay([100, 102, 97.5, 102], {"a": 2})
        self.assertEqual(row[7:11], (True, True, 102, 97.5))

    def test_opening_gaps(self):
        row, = replay([100, 102, 100, 100, 99, 98, 99, 98, 104, 105, 99, 100], {"a": 2})
        self.assertEqual(row[5:11], (99, False, True, False, 104, 104))

    def test_mean_is_trade_weighted_and_rounded_up(self):
        days = [(5, 2)] * (WINDOW - 1)
        self.assertIsNone(prior_mean(days))
        self.assertEqual(prior_mean(days + [(10, 1)]), 2.75)

    def test_compare_to_tick_by_tick_walk(self):
        rng = np.random.default_rng(42)
        for _ in range(300):
            p = np.r_[100, 100 + np.cumsum(rng.choice([-.25, .25], 199))].tolist()
            levels = {"a": .25, "b": 1, "c": 2}
            results = {r[0]: r for r in replay(p, levels)}
            for key, width in levels.items():
                k = next((i for i, v in enumerate(p) if v >= 100 + width), len(p))
                entry = next((j for j in range(k, len(p)) if p[j] < 100), None)
                if entry is None:
                    self.assertNotIn(key, results)
                    continue
                high = max(p[:entry])
                stop = next((i for i in range(entry+1, len(p)) if p[i] >= high), len(p))
                hit = min(p[entry:stop]) <= 2*p[entry]-high
                self.assertEqual(results[key][3:10], (high, entry//4, p[entry], min(p[:entry]) < 100,
                                                       stop < len(p), hit, high if stop < len(p) else p[-1]))


if __name__ == "__main__":
    unittest.main()
