"""Short quote paths with hand-calculated dollar and commission amounts."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_gg_portfolios import drawdown, mark_leg, portfolio


def trades():
    return pd.DataFrame({
        "entry_time": pd.to_datetime(["2020-01-01 01:00:20", "2020-01-01 01:01:00"]),
        "exit_time": pd.to_datetime(["2020-01-01 01:00:40", "2020-01-01 01:01:59"]),
        "fill": [101., 100.], "exit_price": [99., 101.], "gross": [-4., 2.],
    })


class Equity(unittest.TestCase):
    minutes = 18262 * 1440 + np.array([60, 61])
    prices = np.array([100., 102., 98., 99., 100., 99., 103., 101.])

    def test_fill_at_level_marked_to_quote_then_stop_at_level(self):
        gross, sides = mark_leg(trades(), self.minutes, self.prices)
        np.testing.assert_array_equal(gross, [0, 0, 200, -400, -400, -400, -600, 200, -200])
        np.testing.assert_array_equal(sides, [0, 0, 1, 2, 2, 3, 3, 3, 4])
        self.assertEqual(drawdown(gross - 51 * sides), (902, 2, 6))

    def test_sum_synchronous_marks_before_measuring_drawdown(self):
        a = (np.array([0, 1000, 0, 2000]), np.array([0, 1, 1, 2]))
        b = (np.array([0, 500, 1400, 200]), np.array([0, 1, 1, 2]))
        self.assertEqual(portfolio(a, b, 0), (1996, 100, 1, 2))
        self.assertEqual(portfolio(a, b, 1), (1896, 100, 1, 2))

    def test_opening_costs_count_from_initial_zero(self):
        leg = (np.array([0, 0, -50]), np.array([0, 1, 2]))
        self.assertEqual(portfolio(leg, leg, 0), (-304, 304, 0, 2))

    def test_invalid_time_or_overlap_is_rejected(self):
        for bad in ["2020-01-01 01:01:05", "2020-01-01 01:00:40", "2020-01-01 01:02:00"]:
            t = trades()
            t.loc[1, "entry_time"] = pd.Timestamp(bad)
            with self.assertRaises(ValueError):
                mark_leg(t, self.minutes, self.prices)


if __name__ == "__main__":
    unittest.main()
