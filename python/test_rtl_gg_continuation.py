"""Checks for the clock-time control and the level split in analyze_rtl_gg_continuation.py."""
import unittest

import numpy as np
import pandas as pd

from analyze_rtl_gg_continuation import (
    NO_ORDER, after_level, clock_drift, peaks, replay_quotes, rtl_open, same_clock, same_clock_overlap,
)

# Two sessions of three minutes (01:00-01:02). Each minute carries the move to the next
# minute's open, and the last minute its own move: day A +1, +2, +1 and day B -1, 0, +2.
BARS = {
    "date": np.array([20200101] * 3 + [20200102] * 3),
    "day": np.array([18262] * 3 + [18263] * 3),
    "minute": np.array([60, 61, 62] * 2),
    "o": np.array([100.0, 101.0, 103.0, 200.0, 199.0, 199.0]),
    "h": np.array([101.0, 105.0, 104.0, 201.0, 200.0, 202.0]),
    "l": np.array([99.0, 100.0, 102.0, 198.0, 198.0, 199.0]),
    "c": np.array([101.0, 103.0, 104.0, 199.0, 199.0, 201.0]),
}


def events(first, exit_time, exit_price=0.0):
    return pd.DataFrame({"first_time": pd.to_datetime(first, format="ISO8601"),
                         "exit_time": pd.to_datetime(exit_time, format="ISO8601"), "exit_price": exit_price})


class SameClockOverlap(unittest.TestCase):
    def test_seconds_weighted_excluding_own_date_and_overnight_window(self):
        ev = events(["2020-01-01 01:00", "2020-01-02 01:01", "2020-01-01 23:30"],
                    ["2020-01-01 01:01", "2020-01-02 01:03", "2020-01-02 01:00"])
        gg = pd.DataFrame({"entry_time": pd.to_datetime(["2020-01-01 01:00:20", "2020-01-02 01:01:00"]),
                           "exit_time": pd.to_datetime(["2020-01-01 01:01:20", "2020-01-02 01:02:00"])})
        # Actual windows cover 40 + 60 seconds of GG, swapped dates cover 0 + 20.
        count, actual, reference = same_clock_overlap(ev, gg, BARS)
        self.assertEqual(count, 2)
        self.assertAlmostEqual(actual, 100 / 180)
        self.assertAlmostEqual(reference, 20 / 180)

    def test_fill_time_and_submission_time_can_differ(self):
        ev = events(["2020-01-01 01:00"], ["2020-01-01 01:02"])
        rtl = ev.rename(columns={"first_time": "entry_time"})
        times = pd.to_datetime(["2020-01-01 00:59", "2020-01-01 01:00", "2020-01-01 01:02"])
        np.testing.assert_array_equal(rtl_open(rtl, times), [False, True, False])


class SameClockTimes(unittest.TestCase):
    def test_mean_move_per_minute_accumulates_from_midnight(self):
        drift = clock_drift(BARS)[2020]
        np.testing.assert_allclose(drift[[60, 61, 62, 63, 1440]], [0.0, 0.0, 1.0, 2.5, 2.5])

    def test_control_is_two_dollars_per_point_over_the_window(self):
        drift = clock_drift(BARS)
        ev = events(["2020-01-01 01:01:00", "2020-01-01 01:00:00"], ["2020-01-01 01:03", "2020-01-01 01:02:20"])
        np.testing.assert_allclose(same_clock(ev, drift), [5.0, 2.0])

    def test_exit_after_midnight_counts_to_the_end_of_the_start_session(self):
        drift = clock_drift(BARS)
        ev = events(["2020-01-01 01:02:00"], ["2020-01-02 01:00:00"])
        np.testing.assert_allclose(same_clock(ev, drift), [3.0])


class LevelSplit(unittest.TestCase):
    minutes = BARS["day"] * 1440 + BARS["minute"]
    times = pd.to_datetime(["2020-01-01 01:00", "2020-01-01 01:01"])

    def test_exit_minute_counts_quotes_strictly_before_the_exit(self):
        ev = events(["2020-01-01 01:00"] * 2, ["2020-01-01 01:01:40", "2020-01-01 01:01:59"])
        status = pd.Series(["placed", NO_ORDER[1]], index=self.times)
        np.testing.assert_array_equal(peaks(ev, self.minutes, replay_quotes(BARS), status), [101, 105])

    def test_replacement_includes_only_its_opening_quote(self):
        ev = events(["2020-01-01 01:00"], ["2020-01-01 01:02"])
        quotes = replay_quotes(BARS)
        quotes[4] = 102  # Gap above the previous high, followed by a rise to 105.
        for reason in ("placed", NO_ORDER[0], NO_ORDER[2]):
            status = pd.Series(["placed", reason], index=self.times)
            np.testing.assert_array_equal(peaks(ev, self.minutes, quotes, status), [102])

    def test_after_counts_from_the_level_only_when_reached(self):
        ev = events(["2020-01-01 01:00"] * 4, ["2020-01-01 01:02"] * 4, exit_price=104.0)
        levels = np.array([102.0, 104.5, 106.0, np.nan])
        np.testing.assert_allclose(after_level(ev, np.full(4, 105.0), levels), [4.0, -1.0, 0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
