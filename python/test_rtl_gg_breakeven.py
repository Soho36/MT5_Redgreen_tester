"""One independent GG contract on short M30 paths."""
import unittest

import pandas as pd

from analyze_rtl_gg_breakeven import explain_change, replay_leg
from test_rtl_weekly_engine import make


def replay(close, *after, trigger=0.5):
    # Green signal at 01:00, filled at 110 with a 100 stop in the 01:30 bar.
    rows = [(60, 102, 110, 100, 107), (90, 107, max(close, 116), 106, close), *after]
    return replay_leg(make({0: rows}), {}, trigger)


class GreenBreakeven(unittest.TestCase):
    def test_only_a_qualifying_close_moves_the_stop(self):
        drop = (120, 114, 114, 99, 101)
        for close, trigger in [(114, 0.5), (115, 0)]:
            t = replay(close, drop, trigger=trigger).iloc[0]
            self.assertTrue(pd.isna(t.be_time))
            self.assertEqual((t.reason, t.gross), ("sl", -20))
        t = replay(115, drop).iloc[0]
        self.assertEqual(str(t.be_time), "2024-01-01 02:00:00")
        self.assertEqual((t.reason, t.sl, t.exit_price, t.gross), ("breakeven", 100, 110, 0))

    def test_open_below_entry_uses_actual_quote(self):
        t = replay(115, (120, 108, 108, 107, 108)).iloc[0]
        self.assertEqual((t.reason, t.exit_price, t.gross), ("breakeven_gap", 108, -4))

    def test_target_keeps_initial_risk_and_books_only_one_contract(self):
        t = replay(115, (120, 116, 121, 112, 120), (150, 122, 123, 122, 122)).iloc[0]
        self.assertEqual((t.target, t.reason, t.gross), (120, "target", 24))
        direct = replay(120, (120, 119, 119, 118, 118)).iloc[0]
        self.assertEqual((direct.reason, direct.gross), ("target", 18))
        self.assertTrue(pd.isna(direct.be_time))

    def test_stop_frees_gg_for_a_fresh_signal(self):
        after = [(120, 112, 117, 109, 116), (150, 116, 119, 108, 111), (1410, 115, 115, 115, 115)]
        t = replay(115, *after)
        self.assertEqual(list(t.reason), ["breakeven", "sl"])
        self.assertEqual(list(t.fill), [110, 117])
        base = replay(115, *after, trigger=0)
        self.assertEqual(list(base.reason), ["flatten"])
        changes = explain_change(base, t)
        self.assertEqual((changes["shared"], changes["added"], changes["skipped"]), (1, 1, 0))
        self.assertEqual((changes["session_change"], changes["other_entries_net"]), (-10, -17.02))


if __name__ == "__main__":
    unittest.main()
