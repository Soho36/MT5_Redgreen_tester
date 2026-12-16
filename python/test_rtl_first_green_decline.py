"""Check the decline window and pending order selection on synthetic bars."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_first_green_decline import decline
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, replay


class Decline(unittest.TestCase):
    def test_six_bar_drop_uses_only_pre_move_ranges(self):
        c = np.r_[np.full(21, 100.), np.arange(99., 93., -1), 150.]
        chart = pd.DataFrame(dict(o=c, h=c + 1, l=c - 1, c=c))
        chart.loc[24, "l"] = 70
        switch = np.zeros(len(chart), bool)
        score = decline(chart, switch)
        self.assertTrue(score.iloc[:26].isna().all())
        self.assertEqual(score.iloc[26], 3)
        chart.loc[24, "o"] = chart.loc[23, "c"]
        chart.loc[24:] -= 50
        switch[24] = True
        self.assertEqual(decline(chart, switch).iloc[26], 3)

    def test_only_the_red_slot_can_change_the_order(self):
        rows = [(110, 111, 97, 98), (98, 101, 96, 100), (100, 104, 99, 103),
                (103, 113, 102, 112), (112, 112, 112, 112)]
        bars = dict(zip("ohlc", np.array(rows, dtype=float).T))
        bars.update(day=np.full(5, 18262), date=np.full(5, 20200101), minute=60 + 30 * np.arange(5))
        red = 18262 * 48 + 2
        for slots, expected in (({red}, 101), ({red + 1}, 111), (set(), 111)):
            t = replay(bars, replay_quotes(bars), EARLY, {20200101: 180},
                       lower_on_green=True, lower_red_slots=slots)
            self.assertEqual(t.fill.tolist(), [expected])
        cancelled = replay(bars, replay_quotes(bars), EARLY, {20200101: 180},
                           lower_on_green=True, lower_red_slots={red}, cancel_only=True)
        self.assertTrue(cancelled.empty)


if __name__ == "__main__":
    unittest.main()
