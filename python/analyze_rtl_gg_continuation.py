"""Attribute the remaining RTL move to periods before and after a green-high breakout.

Run after compare_small_targets.py. All dollar amounts are gross for one MNQ.
"""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_split_exit import load_control, split_exits


def green_entries(bars):
    """Track every eligible GG order, even while the one-position GG run is occupied."""
    minutes = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])
    times = (minutes[first] * 60).astype("datetime64[s]")
    dates = bars["date"][first]
    opens = bars["o"][first]
    highs = np.maximum.reduceat(bars["h"], first)
    lows = np.minimum.reduceat(bars["l"], first)
    closes = bars["c"][np.r_[first[1:] - 1, len(minutes) - 1]]
    cutoffs = engine.load_cutoffs()
    low_first = engine.low_first(bars["o"], bars["c"])
    quotes = np.column_stack((bars["o"], np.where(low_first, bars["l"], bars["h"]),
                              np.where(low_first, bars["h"], bars["l"]), bars["c"])).ravel()

    pending = None
    records = []
    for j in range(max(1, dates.searchsorted(20160101)), len(first)):
        start = first[j] * 4
        # A resting order can fill on the next bar's first quote before cancellation.
        if pending is not None:
            submitted, high, low = pending
            hits = np.flatnonzero(quotes[first[j - 1] * 4 + 1:start + 1] >= high)
            if hits.size:
                minute, tick = divmod(first[j - 1] * 4 + 1 + hits[0], 4)
                filled = engine.stamp(bars["day"][minute], bars["minute"][minute], tick)
                records.append((submitted, filled, high, low))
                pending = None

        if dates[j] != dates[j - 1]:
            pending = None
        clock = minutes[first[j]] % 1440
        width = (highs[j - 1] - lows[j - 1]) / 0.01
        in_window = 60 <= clock < cutoffs.get(dates[j], engine.CUTOFF)
        if not in_window or not study.CAP[0] <= width <= study.CAP[1]:
            pending = None
        elif closes[j - 1] > opens[j - 1]:
            pending = None
            if highs[j - 1] > opens[j]:
                pending = times[j], highs[j - 1], lows[j - 1]

    orders = pd.DataFrame(records, columns=["submitted", "entry_time", "fill", "sl"])
    assert orders.submitted.is_unique
    return times, orders.set_index("submitted")


def continuations(rtl, times, orders):
    """Split each RTL continuation once. A missed GG trigger retains the full result."""
    events = rtl.loc[rtl.first_time < rtl.exit_time].copy()
    signal_end = times.searchsorted(events.submitted.to_numpy("datetime64[s]"))
    events["immediate"] = times[signal_end + 1] == events.first_time.to_numpy("datetime64[s]")
    events = events.join(orders.add_prefix("green_"), on="first_time")
    events["trigger"] = events.green_entry_time < events.exit_time
    events["extra"] = study.POINT * (events.exit_price - events.first_price)
    events["after"] = study.POINT * (events.exit_price - events.green_fill).where(events.trigger, 0)
    events["before"] = events.extra - events.after
    return events


def summarize(events):
    # Keep whole calendar months together when estimating uncertainty in dollars per event.
    monthly = events.groupby(events.session.dt.to_period("M")).extra.agg(["sum", "count"])
    n = len(monthly)
    draws = np.random.default_rng(42).multinomial(n, np.full(n, 1 / n), size=20_000)
    totals, counts = (draws @ monthly.to_numpy()).T
    interval = np.percentile(totals / counts, [2.5, 97.5])
    print(f"{len(events)} events, {events.trigger.sum()} triggers, "
          f"before {events.before.sum():.2f}, after {events.after.sum():.2f}, "
          f"total {events.extra.sum():.2f}, mean {events.extra.mean():.2f}, "
          f"95% interval [{interval[0]:.2f}, {interval[1]:.2f}]")
    print(events.groupby("trigger")[["before", "after", "extra"]].sum())
    print(events.groupby(events.session.dt.year)[["trigger", "before", "after", "extra"]].sum())


def actual_overlap(events, gg):
    """Intersect half-open holding intervals, including earlier and later GG signals."""
    start = events.first_time.to_numpy("datetime64[s]")
    end = events.exit_time.to_numpy("datetime64[s]")
    entry = gg.entry_time.to_numpy("datetime64[s]")
    exit_time = gg.exit_time.to_numpy("datetime64[s]")
    assert (entry[1:] >= exit_time[:-1]).all()
    left = exit_time.searchsorted(start, side="right")
    right = entry.searchsorted(end, side="left")
    shared = np.timedelta64(0, "s")
    for i in np.flatnonzero(right > left):
        span = slice(left[i], right[i])
        shared += (np.minimum(end[i], exit_time[span]) - np.maximum(start[i], entry[span])).sum()
    already = (entry.searchsorted(start, side="left") > left).sum()
    print(f"Already long and continuing {already}, any overlap {(right > left).sum()}, "
          f"elapsed share {shared / (end - start).sum():.2%}")

    assert gg.submitted.is_unique
    linked = events.join(gg.set_index("submitted").add_prefix("gg_"), on="first_time")
    linked = linked.loc[linked.gg_entry_time < linked.exit_time]
    pairs = linked.loc[linked.immediate]
    gap = (2 * pairs.gg_fill - pairs.gg_sl) - (2 * pairs.fill - pairs.sl)
    print(f"Same-candle GG fills {len(linked)}, immediate pairs {len(pairs)}, "
          f"median entry gap {(pairs.gg_fill - pairs.fill).median()}, "
          f"higher GG targets {(gap > 0).sum()}, median target gap {gap.median()}")
    print(pd.crosstab(np.sign(pairs.gross), np.sign(pairs.gg_gross)))
    example = pairs.loc[pairs.submitted == "2025-05-20 07:30:00"]
    print(example[["entry_time", "fill", "first_time", "first_price", "exit_time", "gross",
                   "gg_entry_time", "gg_fill", "gg_exit_time", "gg_gross"]].to_string(index=False))


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    times, orders = green_entries(bars)
    rtl = split_exits(load_control(1.0), bars)
    gg = pd.read_csv(study.RUN / "trades_gg_1.0.csv",
                     parse_dates=["session", "submitted", "entry_time", "exit_time"])
    study.check_report(gg, ("GG", 1.0))
    study.check_native(gg, 1.0)
    gg = gg.loc[gg.session >= "2016-01-01"]
    matched = orders.loc[gg.submitted]
    for column in ("entry_time", "fill", "sl"):
        np.testing.assert_array_equal(matched[column].to_numpy(), gg[column].to_numpy())
    for period in study.MAIN:
        base = study.period(rtl, period)
        early = study.POINT * (base.first_price - base.fill)
        early_r = early / (study.POINT * base.risk)
        print(f"\n{period}, {len(base)} RTL entries, early {early.sum():.2f} ({early_r.mean():.4f}R), "
              f"1R {base.gross.sum():.2f} ({base.r.mean():.4f}R)")
        events = continuations(base, times, orders)
        assert events.extra.sum() == base.gross.sum() - early.sum()
        summarize(events)
        summarize(events.loc[events.immediate])
        if period == study.MAIN[-1]:
            assert (len(base), base.gross.sum()) == (10_764, 40_983)
            actual_overlap(events, gg)


if __name__ == "__main__":
    main()
