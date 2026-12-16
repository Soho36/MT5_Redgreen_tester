"""Execution order for the optional RTL close-confirmed high TP."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, RTL, replay


def run_trade(*rows, rule=RTL, through=False, last=103, ticks=None):
    # A red signal sets a 101 buy stop and a 97 protective stop.
    candles = [(100, 101, 97, 98), *rows, (last,) * 4]
    n = len(candles)
    bars = dict(zip("ohlc", np.array(candles, dtype=float).T))
    bars.update(day=np.full(n, 18262), date=np.full(n, 20200101), minute=60 + 30 * np.arange(n))
    trades = replay(bars, replay_quotes(bars), rule, {20200101: bars["minute"][-1]},
                    high_tp=True, require_trade_through=through, high_tp_be_ticks=ticks)
    assert len(trades) == 1
    return trades.iloc[0]


class HighTP(unittest.TestCase):
    trigger = (98, 109, 98, 105)

    def test_exact_close_arms_but_trigger_high_cannot_fill(self):
        trade = run_trade(self.trigger, (105, 107, 100, 106))
        self.assertEqual(trade.tp_time, pd.Timestamp("2020-01-01 02:00:00"))
        self.assertEqual((trade.tp, trade.reason, trade.exit_price), (109, "flatten", 103))

    def test_first_high_stays_fixed_and_fills_intrabar(self):
        trade = run_trade(self.trigger, (105, 107, 100, 106), (106, 110, 102, 108))
        self.assertEqual((trade.reason, trade.exit_price), ("high_tp", 109))
        self.assertEqual(trade.exit_time, pd.Timestamp("2020-01-01 02:30:40"))

    def test_wick_does_not_confirm_one_r(self):
        rows = [(98, 109, 98, 104), (104, 110, 100, 108)]
        self.assertTrue(pd.isna(run_trade(*rows).tp))
        self.assertEqual(run_trade(*rows, rule=EARLY).exit_price, 109)

    def test_gap_above_high_on_submission(self):
        trade = run_trade(self.trigger, (111, 112, 95, 98))
        self.assertEqual((trade.tp, trade.exit_price, trade.tp_time), (109, 111, trade.exit_time))

    def test_stop_and_tp_follow_quote_order(self):
        rising = run_trade(self.trigger, (105, 110, 96, 106))
        falling = run_trade(self.trigger, (105, 110, 96, 104))
        self.assertEqual((rising.reason, rising.exit_price), ("sl", 97))
        self.assertEqual((falling.reason, falling.exit_price), ("high_tp", 109))

    def test_trade_through_ignores_touch(self):
        rows = [self.trigger, (105, 109, 96, 104)]
        self.assertEqual(run_trade(*rows).reason, "high_tp")
        self.assertEqual(run_trade(*rows, through=True).reason, "sl")

    def test_flatten_precedes_new_order_but_follows_resting_tp(self):
        self.assertTrue(pd.isna(run_trade(self.trigger, last=110).tp))
        trade = run_trade(self.trigger, (105, 108, 104, 105), last=110)
        self.assertEqual((trade.reason, trade.exit_price), ("high_tp", 109))

    def test_move_stop_only_after_qualifying_close(self):
        trade = run_trade((98, 106, 98, 104), (104, 109, 99, 105),
                          (105, 110, 101, 107), ticks=0)
        self.assertEqual(trade.be_time, pd.Timestamp("2020-01-01 02:30:00"))
        self.assertEqual((trade.reason, trade.exit_price, trade.sl), ("breakeven", 101, 97))

    def test_protection_offset_changes_which_order_fills(self):
        pullback = (105, 110, 101.25, 106)
        self.assertEqual(run_trade(self.trigger, pullback, ticks=0).reason, "high_tp")
        for ticks in (1, 3):
            trade = run_trade(self.trigger, pullback, ticks=ticks)
            self.assertEqual((trade.reason, trade.exit_price), ("breakeven", 101 + ticks * 0.25))
            self.assertEqual(trade.be_time, trade.tp_time)

    def test_stop_already_crossed_when_armed(self):
        trade = run_trade((98, 103, 98, 101.5), (101.5, 104, 100, 103), rule=EARLY, ticks=3)
        self.assertEqual((trade.reason, trade.exit_price), ("breakeven_gap", 101.5))
        self.assertEqual(trade.exit_time, trade.tp_time)

    def test_marketable_tp_precedes_unavailable_stop(self):
        trade = run_trade((98, 101.5, 98, 101.5), (101.5, 104, 100, 103), rule=EARLY, ticks=3)
        self.assertEqual((trade.reason, trade.exit_price), ("high_tp", 101.5))

    def test_stop_before_confirmation_is_unchanged(self):
        trade = run_trade(self.trigger, (96, 110, 94, 103), ticks=1)
        self.assertTrue(pd.isna(trade.be_time))
        self.assertEqual((trade.reason, trade.exit_price), ("sl", 97))


if __name__ == "__main__":
    unittest.main()
