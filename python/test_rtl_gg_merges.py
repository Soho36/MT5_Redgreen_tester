"""Synthetic M30 decisions with one quoted minute per bar."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_gg_merges import EARLY, GATED, GG, HANDOFF, replay
from analyze_rtl_gg_continuation import replay_quotes


def run_bars(rows, rule, start="01:00:00", end="02:00:00"):
    rows = [*rows, (110, 110, 110, 110)]  # final flatten bar
    n = len(rows)
    bars = dict(zip("ohlc", np.array(rows, dtype=float).T))
    bars.update(day=np.full(n, 18262), date=np.full(n, 20200101), minute=60 + 30 * np.arange(n))
    rtl = pd.DataFrame({"entry_time": [pd.Timestamp("2020-01-01 " + start)],
                        "exit_time": [pd.Timestamp("2020-01-01 " + end)]})
    return replay(bars, replay_quotes(bars), rule, {20200101: bars["minute"][-1]}, rtl)


class OrderRules(unittest.TestCase):
    red = (100, 101, 97, 98)
    green = (98, 104, 98, 103)
    breakout = (103, 112, 102, 111)

    def test_gate_requires_rtl_at_submission_and_cancels_on_exit(self):
        rows = [self.green, self.breakout]
        # GG submits at 01:30 and fills on the minute high at 01:30:40.
        self.assertTrue(run_bars(rows, GATED, start="01:30:20").empty)
        self.assertTrue(run_bars(rows, GATED, end="01:30:20").empty)
        self.assertTrue(run_bars(rows, GATED, end="01:30:00").empty)

    def test_fill_precedes_gate_cancellation_and_manages_its_own_exit(self):
        t = run_bars([self.green, self.breakout, (111, 112, 109, 110)], GATED,
                     start="01:30:00", end="01:30:40")
        self.assertEqual(t.reason.tolist(), ["target"])
        self.assertEqual(t.exit_price.tolist(), [111])

    def test_hand_off_uses_exit_candle_and_new_risk(self):
        t = run_bars([self.red, self.green, self.breakout, (111, 112, 109, 110)], HANDOFF)
        self.assertEqual(t.kind.tolist(), [EARLY, GG])
        self.assertEqual(t.exit_time.iloc[0], t.submitted.iloc[1])
        self.assertEqual(t.fill.tolist(), [101, 104])
        self.assertEqual(t.sl.tolist(), [97, 98])
        self.assertEqual(t.reason.tolist(), ["target", "target"])

    def test_hand_off_waits_across_red_and_expires_on_next_green(self):
        red = (103, 103, 99, 101)
        green = (101, 103, 99, 102)
        hit = (102, 105, 100, 104)
        t = run_bars([self.red, self.green, red, hit], HANDOFF)
        self.assertEqual(t.kind.tolist(), [EARLY, GG])
        t = run_bars([self.red, self.green, green, hit], HANDOFF)
        self.assertEqual(t.kind.tolist(), [EARLY])

    def test_no_hand_off_after_stop(self):
        # The opening gap stops RTL before the profitable green close is processed.
        t = run_bars([self.red, self.green, (96, 106, 95, 105)], HANDOFF)
        self.assertEqual(t.kind.tolist(), [EARLY])
        self.assertEqual(t.reason.tolist(), ["sl"])


if __name__ == "__main__":
    unittest.main()
