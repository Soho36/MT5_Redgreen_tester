import unittest

import pandas as pd

from rtl_third_leg import long_exit, session_exits
from test_rtl_weekly_engine import make
from verify_rtl_failed_breakout_short import QuoteIndex


class ThirdLeg(unittest.TestCase):
    def replay(self, minutes, when):
        index = QuoteIndex(make({0: minutes}))
        ts, price, why = long_exit(index, session_exits(index, {}), pd.Timestamp("2024-01-01 " + when), 110, 100)
        return pd.Timestamp(ts, unit="s").strftime("%H:%M:%S"), price, why

    def test_pre_entry_low_and_intrabar_target_touch(self):
        # Rising minute visits the low before the high. Its close is below 1R.
        minutes = [(119, 105, 121, 97, 111), (120, 115, 124, 112, 120), (150, 122, 123, 121, 123)]
        self.assertEqual(self.replay(minutes, "01:59:40"), ("02:30:00", 122, "target"))

    def test_same_minute_stop_after_entry(self):
        minutes = [(119, 105, 111, 98, 99)]
        self.assertEqual(self.replay(minutes, "01:59:20"), ("01:59:40", 100, "sl"))

    def test_gap_stop_precedes_confirmed_target(self):
        minutes = [(119, 106, 125, 104, 122), (120, 98, 99, 97, 98)]
        self.assertEqual(self.replay(minutes, "01:59:40"), ("02:00:00", 100, "sl"))

    def test_entry_at_the_cutoff_is_immediately_flattened(self):
        self.assertEqual(self.replay([(1410, 112, 113, 109, 111)], "23:30:00"), ("23:30:00", 112, "flatten"))

    def test_exact_closing_tick_entry_waits_for_another_close(self):
        minutes = [(119, 121, 124, 102, 120), (120, 115, 116, 99, 101)]
        self.assertEqual(self.replay(minutes, "01:59:59"), ("02:00:40", 100, "sl"))


if __name__ == "__main__":
    unittest.main()
