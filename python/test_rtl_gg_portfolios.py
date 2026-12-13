"""Short quote paths with hand-calculated dollar and commission amounts."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_gg_portfolios import EARLY, GG, RTL, alone, drawdown, leg_names, mark_leg, parse_summaries, portfolio

JOURNAL = """\
13:49:46.856  2026.12.04 23:59:59   RTL 14324 closed, gross 41660.00 | GG 11499 closed, gross 44307.50 | total gross 85967.50
13:49:46.856  2026.12.04 23:59:59   At 0.51 per side | estimated net 59628.04 | max equity DD 7002.39 | net/DD 8.5154
13:49:46.856  final balance 135969.96 USD
14:08:14.015  2019.12.31 23:59:59   RTL 0 closed, gross 0.00 | GG 3 closed, gross -12.50 | total gross -12.50
14:08:14.015  2019.12.31 23:59:59   At 0.51 per side | estimated net -15.56 | max equity DD 20.00 | net/DD -0.7780
"""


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

    def test_fee_override_and_single_leg(self):
        leg = (np.array([0, 0, -50]), np.array([0, 1, 2]))
        self.assertEqual(portfolio(leg, leg, 0, fee=0), (-100, 100, 0, 2))
        self.assertEqual(portfolio(*alone(leg), 0, fee=11), (-72, 72, 0, 2))
        self.assertEqual(portfolio(*alone(leg), 2), (-252, 252, 0, 2))

    def test_invalid_time_or_overlap_is_rejected(self):
        for bad in ["2020-01-01 01:01:05", "2020-01-01 01:00:40", "2020-01-01 01:02:00"]:
            t = trades()
            t.loc[1, "entry_time"] = pd.Timestamp(bad)
            with self.assertRaises(ValueError):
                mark_leg(t, self.minutes, self.prices)


class NativeSummaries(unittest.TestCase):
    def test_parse_journal_pairs_each_count_line_with_its_estimate(self):
        self.assertEqual(parse_summaries(JOURNAL), [
            (2026, 14324, 41660.0, 11499, 44307.5, 0.51, 59628.04, 7002.39),
            (2019, 0, 0.0, 3, -12.5, 0.51, -15.56, 20.0)])

    def test_trade_counts_name_the_enabled_legs(self):
        counts = {EARLY: pd.Series(range(5)), RTL: pd.Series(range(3)), GG: pd.Series(range(4))}
        self.assertEqual(leg_names(counts, 5, 4), [EARLY, GG])
        self.assertEqual(leg_names(counts, 3, 0), [RTL])
        with self.assertRaises(KeyError):
            leg_names(counts, 4, 4)


if __name__ == "__main__":
    unittest.main()
