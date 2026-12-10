"""The M30 replay's candle-range filter, a small close-confirmed target and the same-clock-time
marks of small_targets_equal_time, on synthetic minutes."""
import unittest

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from small_targets_equal_time import EPOCH, marks, stopped_by
from test_rtl_weekly_engine import make

CAP = (1, 20000)   # MinCandleRange=1, MaxCandleRange=20000 at point 0.01: 200 price points


def run(rows, **kw):
    return e.simulate_m30_ea(make({0: rows}), **kw)[0]


# Completed red 01:00 candle: buy stop 1010, stop 1000, risk 10.
SIGNAL = (60, 1008, 1010, 1000, 1002)


class CandleRangeFilter(unittest.TestCase):
    def test_wide_signal_places_no_order(self):
        rows = [(60, 1200, 1250, 1000, 1010), (90, 1010, 1300, 1005, 1290)]
        self.assertEqual(len(run(rows, candle_range=CAP)), 0)
        self.assertEqual(run(rows).iloc[0].fill, 1250)

    def test_wide_non_signal_bar_cancels_the_pending_order(self):
        # The 01:30 bar is green and 215 points wide; it never reaches the buy stop.
        rows = [SIGNAL, (90, 1002, 1005, 790, 1004), (120, 1004, 1015, 1003, 1014)]
        self.assertEqual(len(run(rows, candle_range=CAP)), 0)
        self.assertEqual(run(rows).iloc[0].fill, 1010)

    def test_zero_range_bar_cancels_the_pending_order(self):
        rows = [SIGNAL, (90, 1003, 1003, 1003, 1003), (120, 1003, 1015, 1003, 1014)]
        self.assertEqual(len(run(rows, candle_range=CAP)), 0)
        self.assertEqual(run(rows).iloc[0].fill, 1010)

    def test_exactly_200_points_passes(self):
        rows = [(60, 1200, 1200, 1000, 1010), (90, 1010, 1250, 1005, 1240)]
        self.assertEqual(run(rows, candle_range=CAP).iloc[0].fill, 1200)


class SmallCloseTarget(unittest.TestCase):
    ROWS = [SIGNAL, (90, 1002, 1018, 1001, 1017), (120, 1016, 1016, 1016, 1016)]

    def test_exit_is_the_next_quote_after_a_close_above_the_target(self):
        t = run(self.ROWS, rr=0.1).iloc[0]
        self.assertEqual((t.fill, t.exit_price, t.reason), (1010, 1016, 'target'))   # +0.6R, not +0.1R
        self.assertEqual(str(t.exit_time), '2024-01-01 02:00:00')

    def test_rr1_waits_for_a_close_at_one_r(self):
        self.assertEqual(run(self.ROWS, rr=1.0).iloc[0].reason, 'end_of_data')


class SameClockTimeMarks(unittest.TestCase):
    # Minute bars 100, 101, 102 and 104 (103 missing). A long filled at 10 in minute 100, risk 2,
    # stopped at -1R in minute 104.
    T = np.array([100, 101, 102, 104])
    CLOSE = np.array([10.0, 11.0, 12.0, 14.0])
    TRADE = pd.DataFrame({'entry_time': [str(EPOCH + pd.Timedelta(minutes=100, seconds=20))],
                          'exit_time': [str(EPOCH + pd.Timedelta(minutes=104))],
                          'fill': [10.0], 'risk': [2.0], 'r': [-1.0], 'reason': ['sl']})

    def mark(self, k):
        return marks(self.TRADE, self.T, self.CLOSE, k)[0]

    def test_open_trade_takes_the_minute_close(self):
        self.assertEqual((self.mark(0), self.mark(1)), (0.0, 0.5))

    def test_missing_minute_takes_the_last_close_before_it(self):
        self.assertEqual(self.mark(3), 1.0)

    def test_finished_trade_takes_its_result(self):
        self.assertEqual((self.mark(4), self.mark(None)), (-1.0, -1.0))

    def test_stop_counts_from_its_exit_minute(self):
        self.assertEqual((stopped_by(self.TRADE, 3), stopped_by(self.TRADE, 4)), (0.0, 1.0))


if __name__ == '__main__':
    unittest.main()
