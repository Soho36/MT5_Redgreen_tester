"""Synthetic order timing for the first-green RTL experiment."""
import unittest

import numpy as np

from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, RTL, replay


def run_bars(rows, lower=True, rule=EARLY):
    rows = [*rows, (99, 99, 99, 99)]
    bars = dict(zip("ohlc", np.array(rows, dtype=float).T))
    bars.update(day=np.full(len(rows), 18262), date=np.full(len(rows), 20200101),
                minute=60 + 30 * np.arange(len(rows)))
    return replay(bars, replay_quotes(bars), rule, {20200101: bars["minute"][-1]},
                  lower_on_green=lower)


class FirstGreen(unittest.TestCase):
    red = (110, 111, 97, 98)
    green = (98, 101, 96, 100)
    hit = (100, 104, 99, 103)

    def test_move_below_red_high(self):
        bars = [self.red, self.green, self.hit, (103, 104, 102, 103)]
        self.assertTrue(run_bars(bars, lower=False).empty)
        t = run_bars(bars)
        self.assertEqual(t.fill.tolist(), [101])
        self.assertEqual(t.sl.tolist(), [96])
        self.assertEqual(t.reason.tolist(), ["target"])
        self.assertEqual(run_bars(bars, rule=RTL).reason.tolist(), ["flatten"])

    def test_open_already_at_green_high_keeps_red(self):
        for price in (101, 112):
            t = run_bars([self.red, self.green, (price, 113, 100, 112)])
            self.assertEqual(t.fill.tolist(), [111])
            self.assertEqual(t.sl.tolist(), [97])

    def test_doji_or_no_pending_order(self):
        self.assertTrue(run_bars([self.red, (98, 99, 97, 98), self.green, self.hit]).empty)
        self.assertTrue(run_bars([self.green, self.hit]).empty)

    def test_second_green_does_not_move_entry_again(self):
        t = run_bars([self.red, self.green, (98, 100, 97, 99), (99, 100, 98, 100)])
        self.assertTrue(t.empty)


if __name__ == "__main__":
    unittest.main()
