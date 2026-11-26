import unittest

import numpy as np

from analyze_rtl_confirmed_retest import replay
from test_rtl_sell_limit_fade import at, bars


RED = ("10:00", 100, 101, 99, 99.5)
BREAK = ("10:30", 99.5, 102, 99, 100.5)
CONFIRM = ("11:00", 100.5, 103, 100, 102)
RETEST = ("11:30", 102, 104, 100.75, 102.5)


def simulate(rows, cutoffs=None):
    return replay(bars(rows), np.full(len(rows), 4), cutoffs or {})


class ConfirmedRetestTests(unittest.TestCase):
    def test_wait_for_separate_close_then_retest_and_baseline_target(self):
        trades, orders, _ = simulate([RED, BREAK, CONFIRM, RETEST,
                                      ("12:00", 102.5, 104, 102, 103),
                                      ("12:30", 103.25, 104, 103, 104)])
        self.assertEqual(len(orders), 1)
        t = trades.iloc[0]
        self.assertEqual(t.submitted, at("11:30"))
        self.assertEqual(t.entry_time.floor("min"), at("11:30"))
        self.assertEqual((t.fill_price, t.original_sl, t.reason), (101, 99, "target"))
        self.assertEqual((t.exit_time, t.exit_price), (at("12:30"), 103.25))

    def test_equal_close_and_wick_do_not_confirm(self):
        for close in (101, 100.75):
            _, orders, _ = simulate([RED, BREAK, ("11:00", 100, 104, 100, close), RETEST])
            self.assertTrue(orders.empty)

    def test_break_may_happen_later_but_a_touch_does_not_start_confirmation(self):
        touch = ("10:30", 99.5, 101, 99.5, 100)
        rows = [RED, touch, ("11:00", 100, 102, 99, 101.5),
                ("11:30", 101.5, 103, 101, 102), ("12:00", 102, 104, 100.75, 103)]
        _, orders, _ = simulate(rows)
        self.assertEqual(orders.submitted.tolist(), [at("12:00")])

    def test_missing_confirmation_slot_retires_setup(self):
        _, orders, _ = simulate([RED, BREAK, ("11:30", 101, 103, 101, 102),
                                  ("12:00", 102, 104, 101, 103), ("12:30", 103, 105, 100, 104)])
        self.assertTrue(orders.empty)

    def test_already_marketable_limit_and_cutoff(self):
        gap = ("11:30", 100.75, 104, 100, 102)
        _, orders, skipped = simulate([RED, BREAK, CONFIRM, gap])
        self.assertEqual((len(orders), skipped), (0, 1))
        _, orders, _ = simulate([RED, BREAK, CONFIRM, RETEST], {20200102: 690})
        self.assertTrue(orders.empty)


if __name__ == "__main__":
    unittest.main()
