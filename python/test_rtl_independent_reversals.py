"""Independently active shorts and drawdown interval endpoints."""
import unittest

import pandas as pd

from rtl_independent_reversals import replay_shorts, underwater_episodes
from test_rtl_weekly_engine import make
from verify_rtl_failed_breakout_short import QuoteIndex


class IndependentReversals(unittest.TestCase):
    def test_overlapping_stops_keep_their_own_risk(self):
        bars = make({0: [(90, 100, 103, 99, 101), (91, 101, 105, 98, 99),
                         (92, 99, 108, 96, 106), (119, 106, 107, 89, 90)]})
        times = pd.to_datetime(["2024-01-01 01:30:00", "2024-01-01 01:31:40"])
        parents = pd.DataFrame(dict(entry_time=times - pd.Timedelta(minutes=1), exit_time=times,
                                    exit_price=[100, 98], fill=[110, 108]))
        shorts = replay_shorts(QuoteIndex(bars), parents, {})
        self.assertEqual(list(shorts.reason), ["target", "sl"])
        self.assertEqual(list(shorts.exit_price), [90, 108])
        self.assertLess(shorts.exit_time.iloc[1], shorts.exit_time.iloc[0])

    def test_drawdown_uses_last_peak_and_first_trough_and_keeps_unrecovered_episode(self):
        dates = pd.date_range("2020-01-01", periods=7)
        pnl = pd.DataFrame({"original": [10, 0, -7, 0, 7, -4, 1],
                            "reversed": [20, 1, 3, 5, -12, 4, 3]}, index=dates)
        first, second = underwater_episodes(pnl).itertuples(index=False)
        self.assertEqual((first.peak, first.trough, first.recovery), (dates[1], dates[2], dates[4]))
        self.assertEqual((first.short_to_trough, first.short_to_recovery), (3, -4))
        self.assertTrue(pd.isna(second.recovery))
        self.assertEqual((second.original_drop, second.short_to_trough), (-4, 4))


if __name__ == "__main__":
    unittest.main()
