"""Checks for the Legacy MAE overlay on a long MNQ baseline."""
import unittest

from compare_propfirm_legacy_mae import allowance
from test_rtl_intrabar_tp import run


class LegacyMae(unittest.TestCase):
    def test_budget_boundaries_in_cents(self):
        for profit, expected in [(-100, 75000), (259999, 75000), (260000, 78000),
                                 (260199, 78050), (519999, 155950), (520000, 260000)]:
            with self.subTest(profit=profit):
                self.assertEqual(allowance(profit, "graduated"), expected)
        self.assertEqual(allowance(520000, "30pct"), 156000)

    def test_pre_entry_wick_ignored_then_stop_executes_at_cap(self):
        trade = run([(90, 105, 112, 99, 111), (91, 111, 113, 104, 108)],
                    tp=None, max_loss_points=5).iloc[0]
        self.assertEqual((trade.sl, trade.exit_price, trade.reason), (100, 105, "mae_stop"))
        self.assertEqual(trade.exit_time.minute, 31)

    def test_original_target_retains_original_risk(self):
        trade = run([(90, 105, 119, 104, 118), (120, 118, 119, 106, 117),
                     (150, 117, 121, 116, 121), (180, 122, 122, 117, 119)],
                    tp=None, max_loss_points=5).iloc[0]
        self.assertEqual((trade.exit_time.hour, trade.exit_price, trade.reason), (3, 122, "target"))

    def test_loose_cap_keeps_original_stop(self):
        trade = run([(90, 105, 112, 104, 111), (91, 111, 113, 99, 105)],
                    tp=None, max_loss_points=12).iloc[0]
        self.assertEqual((trade.exit_price, trade.reason), (100, "sl"))
