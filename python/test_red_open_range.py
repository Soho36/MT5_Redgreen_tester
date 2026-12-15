"""Independent checks for the previous-20 M30 range test."""
import unittest

import numpy as np
import pandas as pd

from red_open_range import PCTS, compare, describe, rolling_range, thresholds


class RangeTest(unittest.TestCase):
    def test_exact_and_fractional_tick(self):
        for ticks in [0, 1, 200, 201, 3999, 4000, 4001]:
            levels = thresholds(ticks)
            self.assertEqual(levels["10pt"], 10)
            for p in PCTS:
                minimum = levels[f"{p}%"]
                exact = ticks * p / 8000
                self.assertEqual(minimum % .25, 0)
                self.assertGreaterEqual(minimum, max(.25, exact))
                self.assertLess(minimum, max(.25, exact)+.25)
        self.assertEqual(thresholds(4000)["20%"], 10)
        self.assertEqual(thresholds(4001)["20%"], 10.25)

    def test_floor_changes_only_small_rounded_minima(self):
        for ticks, raw, hybrid in [(800, 3, 5), (1266, 4.75, 5), (1267, 5, 5),
                                   (1333, 5, 5), (1334, 5.25, 5.25), (4000, 15, 15)]:
            levels = thresholds(ticks)
            self.assertEqual(levels["30%"], raw)
            self.assertEqual(levels["30%_floor5"], hybrid)

    def test_bars_include_overnight_and_exclude_current(self):
        # Each half hour's two records put high and low in different sub-bars.
        starts = np.arange(23)*1800
        starts[19:] += 3600
        t = (starts[:, None] + [0, 1740]).ravel()
        p = np.full((len(t), 4), 100.)
        p[::2, 1] += np.arange(23)
        p[1::2, 2] -= 1
        z = rolling_range(t, p)
        self.assertTrue(z.iloc[:20].isna().all())
        self.assertEqual(z.iloc[20], 4*sum(range(1, 21)))
        self.assertEqual(z.iloc[21], 4*sum(range(2, 22)))
        p[40, 1] += 500
        edited = rolling_range(t, p)
        self.assertEqual(edited.iloc[20], z.iloc[20])
        self.assertEqual(edited.iloc[21], z.iloc[21] + 2000)

    def test_mean_of_percentages_skips_flat_lookback(self):
        bars = pd.DataFrame(dict(avg_range=[0, 10, 40], tick_sum=[0, 800, 3200]))
        stats = describe(bars)
        self.assertEqual(stats["defined_pct_bars"], 2)
        self.assertEqual(stats["mean_fixed_pct"], 62.5)
        self.assertAlmostEqual(stats["pct_of_mean"], 60)
        self.assertEqual(stats["floor_raised"], 2)

    def test_paired_daily_returns_include_idle_dates(self):
        dates = pd.date_range("2020-01-01", periods=3)
        bars = pd.DataFrame({"start": dates})
        x = pd.DataFrame(dict(start=dates[:2], rule=["10pt", "20%"], net=[-2., 4.],
                              risk=[10., 4.], stopped=[True, False], net_1r=[-2., 3.]))
        results = {r["rule"]: r for r in compare(x, bars, "all", True)}
        self.assertEqual(results["20%"]["delta_day"], 2)
        self.assertEqual(results["10pt"]["dd"], 2)
        self.assertEqual(results["10pt"]["lo_day"], 0)


if __name__ == "__main__":
    unittest.main()
