"""Attribute the remaining RTL move to periods before and after a green-high breakout.

Run after compare_small_targets.py. All dollar amounts are gross for one MNQ.

The before/after split is descriptive only. A GG order sits above the price where a
continuation starts, so the move up to it is positive whenever it fills, and the
continuations that never reach it mostly lose. fake_levels() shows that a random level
at a similar height splits the dollars about the same way. same_clock() compares each
continuation with a long held over the same clock times on every session of that year.
"""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_split_exit import load_control, split_exits

# Why a bar after a completed candle got no GG order, in the order the EA checks.
NO_ORDER = ("outside window or cap", "not green", "opened at or above the high")


def replay_quotes(bars):
    """Four modeled quotes per minute in the order used to generate the trade lists."""
    low_first = engine.low_first(bars["o"], bars["c"])
    return np.column_stack((bars["o"], np.where(low_first, bars["l"], bars["h"]),
                            np.where(low_first, bars["h"], bars["l"]), bars["c"])).ravel()


def quote_indices(minutes, timestamps):
    """Locate trade events on the replay path without rounding to a nearby quote."""
    seconds = np.asarray(timestamps, dtype="datetime64[s]").astype(np.int64)
    minute, offset = np.divmod(seconds, 60)
    i = minutes.searchsorted(minute)
    ticks = np.asarray(engine.TICK_SECONDS)
    k = ticks.searchsorted(offset)
    if (i >= len(minutes)).any() or (k >= len(ticks)).any() or (
            (minutes[i] != minute).any() or (ticks[k] != offset).any()):
        raise ValueError("Trade timestamp missing from the replay path")
    return len(ticks) * i + k


def green_entries(bars, quotes=None):
    """Track every eligible GG order, even while the one-position GG run is occupied.

    Returns the M30 open times, each bar's order status (``placed`` or a NO_ORDER reason)
    and the orders indexed by submission time. ``fill`` is the order level and
    ``entry_time`` is NaT for an order that never filled.
    """
    minutes = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])
    times = (minutes[first] * 60).astype("datetime64[s]")
    dates = bars["date"][first]
    opens = bars["o"][first]
    highs = np.maximum.reduceat(bars["h"], first)
    lows = np.minimum.reduceat(bars["l"], first)
    closes = bars["c"][np.r_[first[1:] - 1, len(minutes) - 1]]
    cutoffs = engine.load_cutoffs()
    if quotes is None:
        quotes = replay_quotes(bars)

    status = np.full(len(first), "", dtype=object)
    pending = None
    placed, fills = [], []
    for j in range(max(1, dates.searchsorted(20160101)), len(first)):
        start = first[j] * 4
        # A resting order can fill on the next bar's first quote before cancellation.
        if pending is not None:
            submitted, high, low = pending
            hits = np.flatnonzero(quotes[first[j - 1] * 4 + 1:start + 1] >= high)
            if hits.size:
                minute, tick = divmod(first[j - 1] * 4 + 1 + hits[0], 4)
                filled = engine.stamp(bars["day"][minute], bars["minute"][minute], tick)
                fills.append((submitted, filled))
                pending = None

        if dates[j] != dates[j - 1]:
            pending = None
        clock = minutes[first[j]] % 1440
        width = (highs[j - 1] - lows[j - 1]) / 0.01
        in_window = 60 <= clock < cutoffs.get(dates[j], engine.CUTOFF)
        if not in_window or not study.CAP[0] <= width <= study.CAP[1]:
            pending = None
            status[j] = NO_ORDER[0]
        elif closes[j - 1] > opens[j - 1]:
            pending = None
            if highs[j - 1] > opens[j]:
                pending = times[j], highs[j - 1], lows[j - 1]
                placed.append(pending)
                status[j] = "placed"
            else:
                status[j] = NO_ORDER[2]
        else:
            status[j] = NO_ORDER[1]

    orders = pd.DataFrame(placed, columns=["submitted", "fill", "sl"]).set_index("submitted")
    filled = pd.DataFrame(fills, columns=["submitted", "entry_time"]).set_index("submitted")
    orders = orders.join(filled)
    assert orders.index.is_unique and filled.index.isin(orders.index).all()
    return times, pd.Series(status, index=times), orders


def continuations(rtl, times, status, orders):
    """Split each RTL continuation once. A missed GG trigger retains the full result."""
    events = rtl.loc[rtl.first_time < rtl.exit_time].copy()
    signal_end = times.searchsorted(events.submitted.to_numpy("datetime64[s]"))
    events["immediate"] = times[signal_end + 1] == events.first_time.to_numpy("datetime64[s]")
    events["order"] = status.loc[events.first_time].to_numpy()
    events = events.join(orders.add_prefix("green_"), on="first_time")
    assert events.order.eq("placed").equals(events.green_fill.notna())
    events["trigger"] = events.green_entry_time < events.exit_time
    events["extra"] = study.POINT * (events.exit_price - events.first_price)
    events["after"] = study.POINT * (events.exit_price - events.green_fill).where(events.trigger, 0)
    events["before"] = events.extra - events.after
    return events


def clock_drift(bars):
    """Per calendar year: mean price change from midnight to the start of each minute of the day."""
    day, minute = bars["day"], bars["minute"]
    same_day = np.r_[day[1:] == day[:-1], False]
    # Each minute carries the move to the next minute's open; a session's last minute its own move.
    move = np.where(same_day, np.r_[bars["o"][1:], 0.0] - bars["o"], bars["c"] - bars["o"])
    years = bars["date"] // 10000
    drift = {}
    for year in np.unique(years):
        rows = years == year
        sessions = np.unique(day[rows]).size
        drift[int(year)] = np.r_[0.0, np.cumsum(np.bincount(minute[rows], move[rows], 1440))] / sessions
    return drift


def same_clock(events, drift):
    """Dollars a long made over each continuation's clock window, averaged over that year's sessions."""
    start, end = events.first_time, events.exit_time
    a = ((start - start.dt.normalize()).dt.total_seconds() // 60).astype(int)
    b = ((end - end.dt.normalize()).dt.total_seconds() // 60).astype(int)
    b = b.where(end.dt.normalize().eq(start.dt.normalize()), 1440)  # holiday fallback after midnight
    return study.POINT * np.array([drift[y][j] - drift[y][i] for y, i, j in zip(start.dt.year, a, b)])


def peaks(events, minutes, quotes, status):
    """Highest quote eligible for a hypothetical buy stop during each continuation.

    A new green signal, invalid window/range, or date change supersedes the
    resting order *after* its opening quote. Exclude the RTL exit quote itself.
    """
    times = status.index.to_numpy("datetime64[s]")
    days = times.astype("datetime64[D]")
    reset = status.ne(NO_ORDER[1]).to_numpy() | np.r_[True, days[1:] != days[:-1]]
    changes = quote_indices(minutes, times[reset])
    start = quote_indices(minutes, events.first_time)
    stop = quote_indices(minutes, events.exit_time)
    next_reset = np.r_[changes, len(quotes)][changes.searchsorted(start, side="right")]
    end = np.minimum(stop, next_reset + 1)
    return np.array([quotes[a + 1:b].max(initial=-np.inf) for a, b in zip(start, end)])


def after_level(events, peak, levels):
    """Dollars from each level to RTL's exit when the price reached the level first, else zero."""
    reached = peak >= levels
    return study.POINT * np.where(reached, events.exit_price.to_numpy() - levels, 0.0)


def fake_levels(events, minutes, quotes, status, draws=5000, seed=42):
    """Shuffle distances within year among the same eligible trades, keeping order lifetimes."""
    eligible = events.loc[events.order.eq("placed")]
    peak = peaks(eligible, minutes, quotes, status)
    start = eligible.first_price.to_numpy()
    real = eligible.green_fill.to_numpy()
    distance = real - start
    assert (distance > 0).all()
    np.testing.assert_array_equal(peak >= real, eligible.trigger)
    np.testing.assert_array_equal(after_level(eligible, peak, real), eligible.after)

    groups = eligible.groupby(eligible.session.dt.year).indices
    rng = np.random.default_rng(seed)
    shuffled = distance.copy()
    fake = np.empty(draws)
    for k in range(draws):
        for rows in groups.values():
            shuffled[rows] = rng.permutation(distance[rows])
        fake[k] = after_level(eligible, peak, start + shuffled).sum()
    low, mid, high = np.percentile(fake, [2.5, 50, 97.5])
    actual = eligible.after.sum()
    print(f"Live order windows on {len(eligible)} eligible continuations: real {actual:.2f} after, "
          f"{draws} shuffles median {mid:.2f}, middle 95% {low:.2f} to {high:.2f}, "
          f"at least the real amount in {(fake >= actual).mean():.2%}")


def interval(values, sessions, mean=True):
    """95% interval from resampling whole calendar months 20,000 times."""
    monthly = pd.Series(values, index=sessions.index).groupby(sessions.dt.to_period("M")).agg(["sum", "count"])
    n = len(monthly)
    draws = np.random.default_rng(42).multinomial(n, np.full(n, 1 / n), size=20_000)
    totals, counts = (draws @ monthly.to_numpy()).T
    return np.percentile(totals / counts if mean else totals, [2.5, 97.5])


def summarize(events, drift):
    control = same_clock(events, drift)
    lo, hi = interval(events.extra, events.session)
    blo, bhi = interval(events.before, events.session, mean=False)
    clo, chi = interval(events.extra - control, events.session)
    held = (events.exit_time - events.first_time).dt.total_seconds() / 60
    print(f"{len(events)} events, {events.trigger.sum()} triggers, "
          f"before {events.before.sum():.2f} (total 95% interval [{blo:.2f}, {bhi:.2f}]), "
          f"after {events.after.sum():.2f}, total {events.extra.sum():.2f}, "
          f"mean {events.extra.mean():.2f}, 95% interval [{lo:.2f}, {hi:.2f}]")
    print(f"Median {held.median():.0f} minutes held. Same clock times {control.mean():.2f} per event, "
          f"difference {(events.extra - control).mean():.2f}, 95% interval [{clo:.2f}, {chi:.2f}]")
    group = events.order.where(events.order.ne("placed"),
                               np.where(events.trigger, "filled before RTL exit", "not filled before RTL exit"))
    print(events.groupby(group)[["before", "after", "extra"]].agg(["count", "sum"]).to_string())
    print(f"Losses among continuations without a GG fill: {(events.extra[~events.trigger] < 0).mean():.1%}")
    print(events.assign(n=1, clock=control).groupby(events.session.dt.year)[
        ["n", "trigger", "extra", "clock"]].sum().round(2).to_string())


def same_clock_overlap(events, gg, bars):
    """Compare GG time long in RTL windows with the same windows on other dates of that year."""
    entry = gg.entry_time.to_numpy("datetime64[s]").astype(np.int64)
    exit_time = gg.exit_time.to_numpy("datetime64[s]").astype(np.int64)
    # Cumulative seconds increase at unit slope inside GG trades and stay flat between them.
    elapsed = np.r_[0, np.cumsum(exit_time - entry)]
    boundaries = np.column_stack((entry, exit_time)).ravel()
    cumulative = np.column_stack((elapsed[:-1], elapsed[1:])).ravel()

    def occupied(start, end):
        return np.interp(end, boundaries, cumulative) - np.interp(start, boundaries, cumulative)

    dates = pd.to_datetime(np.unique(bars["day"]), unit="D")
    intraday = events.first_time.dt.normalize() == events.exit_time.dt.normalize()
    actual = reference = duration = 0
    for year, group in events.loc[intraday].groupby(events.first_time.dt.year):
        days = dates[dates.year == year].to_numpy("datetime64[s]").astype(np.int64)
        start = group.first_time.to_numpy("datetime64[s]").astype(np.int64)
        end = group.exit_time.to_numpy("datetime64[s]").astype(np.int64)
        same_day = occupied(start, end).sum()
        all_days = occupied(days[:, None] + start % 86400, days[:, None] + end % 86400)
        reference += (all_days.sum() - same_day) / (len(days) - 1)
        actual += same_day
        duration += (end - start).sum()
    return intraday.sum(), actual / duration, reference / duration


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
    if len(example):
        print(example[["entry_time", "fill", "first_time", "first_price", "exit_time", "gross",
                       "gg_entry_time", "gg_fill", "gg_exit_time", "gg_gross"]].to_string(index=False))


def rtl_open(rtl, timestamps):
    """The October definition includes the entry quote and excludes the exit quote."""
    t = timestamps.to_numpy("datetime64[s]")
    entry = rtl.entry_time.to_numpy("datetime64[s]")
    end = rtl.exit_time.to_numpy("datetime64[s]")
    assert (entry[1:] >= end[:-1]).all()
    return entry.searchsorted(t, side="right") > end.searchsorted(t, side="right")


def gg_by_rtl_state(rtl, gg):
    """Describe existing GG fills at two decision times, keeping the trade list fixed."""
    at_fill = rtl_open(rtl, gg.entry_time)
    at_order = rtl_open(rtl, gg.submitted)
    print(f"GG fills with RTL open: {at_fill.sum()}, of which {(at_fill & ~at_order).sum()} "
          f"were placed with RTL flat and {(at_fill & gg.entry_time.isin(rtl.entry_time)).sum()} "
          "share an RTL entry timestamp")
    for when, active in (("fill", at_fill), ("submission", at_order)):
        # Draw the same calendar months for both groups, then recompute trade-weighted means.
        by_month = gg.r.groupby([gg.session.dt.to_period("M"), active]).agg(["sum", "count"])
        monthly = by_month.unstack(fill_value=0)
        n = len(monthly)
        draws = np.random.default_rng(42).integers(n, size=(20_000, n))
        sample = monthly.to_numpy()[draws].sum(axis=1)
        flat_sum, open_sum, flat_n, open_n = sample.T
        lo, hi = np.percentile(open_sum / open_n - flat_sum / flat_n, [2.5, 97.5])
        held, flat = gg.r[active].mean(), gg.r[~active].mean()
        print(f"At GG {when}: RTL open {held:+.4f}R ({active.sum()}), flat {flat:+.4f}R "
              f"({(~active).sum()}), gap {held-flat:+.4f}R [{lo:+.4f}, {hi:+.4f}]")
    return gg.r[at_fill].mean() - gg.r[~at_fill].mean()


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    times, status, orders = green_entries(bars, quotes)
    drift = clock_drift(bars)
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
        events = continuations(base, times, status, orders)
        assert events.extra.sum() == base.gross.sum() - early.sum()
        for group in (events, events.loc[events.immediate]):
            summarize(group, drift)
            fake_levels(group, minutes, quotes, status)
        gg_by_rtl_state(base, study.period(gg, period))
        if period == study.MAIN[-1]:
            assert (len(base), base.gross.sum()) == (10_764, 40_983)
        actual_overlap(events, gg)
        count, actual, reference = same_clock_overlap(events, gg, bars)
        print(f"GG time long in {count} intraday windows: actual {actual:.2%}, "
              f"same clock on other sessions of the year {reference:.2%}")


if __name__ == "__main__":
    main()
