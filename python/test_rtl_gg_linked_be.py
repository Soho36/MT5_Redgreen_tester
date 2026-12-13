"""Verify the exact quote on which an RTL sale may protect an existing GG fill."""
import unittest

import pandas as pd

from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, GG, LINKED, replay
from test_rtl_weekly_engine import make


def linked(rows, sales, min_profit_points=0.0):
    # GG buys at 110, risks to 100 and targets an M30 close at 120.
    bars = make({0: [(60, 102, 110, 100, 107), *rows, (1410, 115, 115, 115, 115)]})
    rtl = pd.DataFrame(sales, columns=["exit_time", "fill", "exit_price", "reason"])
    rtl["exit_time"] = pd.Timestamp("2024-01-01") + pd.to_timedelta(rtl.exit_time, unit="min")
    return replay(bars, replay_quotes(bars), LINKED, {}, rtl, min_profit_points=min_profit_points)


class LinkedBreakeven(unittest.TestCase):
    breakout = (90, 107, 116, 106, 114)
    pullback = (120, 113, 114, 108, 109)
    sale = (120, 112, 113, "target")

    def test_real_rtl_sale_moves_existing_gg_stop_and_releases_next_entry(self):
        bars = make({0: [(60, 107, 110, 100, 103), (90, 103, 109, 101, 108),
                         (120, 108, 118, 107, 114), (150, 112, 115, 107, 114),
                         (180, 114, 116, 106, 108), (1410, 115, 115, 115, 115)]})
        quotes = replay_quotes(bars)
        rtl = replay(bars, quotes, EARLY, {})
        self.assertEqual(list(rtl.reason), ["target"])
        self.assertEqual(list(replay(bars, quotes, GG, {}).reason), ["flatten"])
        g = replay(bars, quotes, LINKED, {}, rtl)
        self.assertEqual(g.reason.tolist(), ["breakeven", "sl"])
        self.assertEqual(g.be_time.iloc[0], rtl.exit_time.iloc[0])
        self.assertEqual(g.sl.tolist(), [101, 107])
        self.assertEqual(g.exit_price.tolist(), [109, 107])

    def test_rtl_sale_must_be_a_profitable_target(self):
        for fill, why in [(113, "target"), (114, "target"), (112, "flatten"), (112, "fallback")]:
            t = linked([self.breakout, self.pullback], [(120, fill, 113, why)])
            self.assertTrue(t.be_time.isna().all())
            self.assertEqual(t.reason.tolist(), ["flatten"])

    def test_same_quote_entry_is_too_late(self):
        t = linked([(90, 107, 108, 105, 106), self.pullback], [self.sale])
        self.assertEqual(t.entry_time.iloc[0], pd.Timestamp("2024-01-01 02:00"))
        self.assertTrue(t.be_time.isna().all())

    def test_fee_check_applies_to_both_legs_at_the_sale(self):
        for bid, rtl_fill in [(113, 112.5), (110.5, 109), (111, 110)]:
            path = [self.breakout, (120, bid, 114, 108, 109)]
            sale = [(120, rtl_fill, bid, "target")]
            self.assertEqual(linked(path, sale).reason.tolist(), ["breakeven"])
            expected = "breakeven" if bid == 111 else "flatten"
            self.assertEqual(linked(path, sale, 0.51).reason.tolist(), [expected])

    def test_gg_must_already_be_profitable_with_no_delayed_move(self):
        for bid in (109, 110):
            t = linked([self.breakout, (120, bid, 115, 108, 114), (150, 114, 115, 108, 109)],
                       [(120, 105, bid, "target")])
            self.assertTrue(t.be_time.isna().all())
            self.assertEqual(t.reason.tolist(), ["flatten"])

    def test_target_priority_and_no_rearming(self):
        direct = linked([(90, 107, 121, 106, 120), self.pullback], [self.sale])
        self.assertEqual(direct.reason.tolist(), ["target"])
        self.assertTrue(direct.be_time.isna().all())
        t = linked([self.breakout, (120, 113, 118, 111, 115), (150, 116, 121, 115, 120),
                    (180, 119, 120, 118, 119)], [self.sale, (150, 115, 116, "target")])
        self.assertEqual(t.be_time.iloc[0], pd.Timestamp("2024-01-01 02:00"))
        self.assertEqual(t.reason.tolist(), ["target"])
        self.assertEqual(t.exit_price.tolist(), [119])


if __name__ == "__main__":
    unittest.main()
