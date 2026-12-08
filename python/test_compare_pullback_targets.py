"""Target switching after a pullback to the signal midpoint, on synthetic GG minutes."""
import unittest

import pandas as pd

import rtl_weekly_engine as e
from compare_pullback_targets import midpoint, simulate
from test_rtl_weekly_engine import make

# Green 01:00 signal: high 110, low 100, midpoint 105. The buy stop goes in at 01:30 and fills at 110.
# Thresholds: original 120, 2:1 from the midpoint 115, 1:1 from the midpoint 110.
SIGNAL = [(60, 100, 110, 100, 110), (90, 109, 109.5, 108, 109), (91, 109, 111, 109, 111)]
CUTOFF = [(1410, 113, 113, 113, 113)]


def first_trade(minutes, arm):
    trades, _ = simulate(make({0: SIGNAL + minutes + CUTOFF}), {}, "green", arm)
    trade = trades.iloc[0]
    assert trade.fill == 110 and trade.sl == 100
    return trade, pd.Timestamp(trade.exit_time).strftime("%H:%M")


class PullbackTargets(unittest.TestCase):
    def test_midpoint_rounds_half_ticks_up(self):
        self.assertEqual(midpoint(110, 100), 105)
        self.assertEqual(midpoint(110, 100.25), 105.25)

    def test_each_arm_after_a_pullback(self):
        minutes = [(92, 111, 111, 104, 104.5),        # ask 104.25 reaches the midpoint
                   (119, 104.5, 110.5, 104.5, 110.5),  # 01:30 bar closes at 110.5
                   (120, 110.25, 110.5, 110, 110.25),
                   (150, 110, 116, 110, 116),          # 02:30 bar closes at 116
                   (180, 115.5, 115.5, 115.5, 115.5)]
        expected = {"rr1": ("target", "02:00", 110.25), "rr2": ("target", "03:00", 115.5),
                    "original": ("flatten", "23:30", 113), "cut": ("mid_stop", "01:32", 105)}
        for arm, (reason, time, price) in expected.items():
            with self.subTest(arm=arm):
                trade, exit_time = first_trade(minutes, arm)
                self.assertEqual((trade.reason, exit_time, trade.exit_price), (reason, time, price))

    def test_closes_before_the_pullback_keep_the_original_target(self):
        minutes = [(119, 111, 112, 111, 112),         # closes above 110 before any pullback
                   (120, 112, 112, 104, 104),         # pullback inside the 02:00 bar
                   (149, 104, 111, 104, 111),
                   (150, 110.75, 110.75, 110.75, 110.75)]
        trade, exit_time = first_trade(minutes, "rr1")
        self.assertEqual((trade.reason, exit_time, trade.exit_price), ("target", "02:30", 110.75))

    def test_pullback_on_a_bar_open_does_not_reuse_the_previous_close(self):
        minutes = [(119, 111, 111.5, 111, 111.5),     # 01:30 bar closes at 111.5
                   (120, 104, 104.5, 104, 104.5),     # the 02:00 bar opens at the pullback
                   (149, 104.5, 110.5, 104.5, 110.5),
                   (150, 110.25, 110.25, 110.25, 110.25)]
        trade, exit_time = first_trade(minutes, "rr1")
        self.assertEqual((trade.reason, exit_time, trade.exit_price), ("target", "02:30", 110.25))

    def test_original_arm_is_the_engine(self):
        bars = make({0: SIGNAL + [(92, 111, 111, 104, 104.5), (119, 104.5, 110.5, 104.5, 110.5)] + CUTOFF})
        mine, _ = simulate(bars, {}, "green", "original")
        engine, _ = e.simulate_m30_ea(bars, signal="green")
        cols = ["submitted", "entry_time", "exit_time", "exit_price", "reason"]
        self.assertEqual(mine[cols].astype(str).values.tolist(), engine[cols].astype(str).values.tolist())


if __name__ == "__main__":
    unittest.main()
