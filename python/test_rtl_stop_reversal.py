"""Event ordering for RTL stop reversals on synthetic M1 bars."""
import unittest

from rtl_stop_reversal import simulate, verify_pairs
from test_rtl_weekly_engine import make
from verify_rtl_failed_breakout_short import QuoteIndex

SIGNAL = [(60, 109, 110, 100, 102), (90, 105, 106, 104, 105), (91, 106, 111, 105, 110)]
CUTOFF = (1410, 98, 99, 97, 98)


def replay(tail, mode="exact_close"):
    trades = simulate(QuoteIndex(make({0: SIGNAL + tail + [CUTOFF]})), {}, mode)
    verify_pairs(trades)
    return trades


class StopReversal(unittest.TestCase):
    def test_wait_for_close_and_include_equality(self):
        tail = [(92, 108, 109, 87, 98), (119, 98, 105, 91, 92),
                (149, 92, 99, 87, 90), (150, 91, 94, 90, 93)]
        for mode, price, when in [("exact_close", 90, "02:29:59"), ("next_ask", 91.25, "02:30:00")]:
            with self.subTest(mode=mode):
                short = replay(tail, mode).iloc[1]
                self.assertEqual((short.fill, short.sl, short.target, short.reason), (100, 110, 90, "target"))
                self.assertEqual((short.exit_price, short.exit_time.strftime("%H:%M:%S")), (price, when))

    def test_entry_bar_close_can_exceed_one_r(self):
        short = replay([(119, 108, 109, 84, 86)]).iloc[1]
        self.assertEqual((short.reason, short.exit_price), ("target", 86))

    def test_short_can_stop_in_same_minute_without_reversing_again(self):
        trades = replay([(92, 101, 111, 98, 108)])
        self.assertEqual(list(trades.reason), ["sl", "sl"])
        self.assertEqual(list(trades.exit_price), [100, 110])

    def test_bounce_before_reversal_does_not_stop_short(self):
        short = replay([(92, 109, 114, 98, 99)]).iloc[1]
        self.assertEqual((short.reason, short.exit_price), ("flatten", 98.25))

    def test_long_target_never_reverses(self):
        trades = replay([(119, 112, 124, 112, 123), (120, 122, 123, 122, 123)])
        self.assertEqual(list(trades.side), ["long"])
        self.assertEqual(list(trades.reason), ["target"])


if __name__ == "__main__":
    unittest.main()
