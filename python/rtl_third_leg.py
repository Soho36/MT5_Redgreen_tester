"""Model an independent long on every stopped 1R reversal short, using its original red candle."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze_rtl_vwap import max_dd
from project_paths import PROJECT_ROOT
from rtl_independent_reversals import END, OUT as FIRST_TWO
from rtl_sell_limit_fade import COST, PERIODS, POINT_VALUE
from rtl_weekly_engine import CUTOFF, load_cutoffs
from run_rtl_reversed_short import RUN as NATIVE
from verify_rtl_failed_breakout_short import epoch, load_quote_index

OUT = PROJECT_ROOT / "Reports/rtl_third_leg_20261209"


def session_exits(index, cutoffs):
    """First quote at the cutoff, or next session's first quote if the cutoff bar was missing."""
    events = {}
    previous = flattened = None
    for i in index.starts:
        day = index.b["date"][i]
        if previous is not None and day != previous and flattened != previous:
            events[i] = "fallback"
        if index.b["minute"][i] // 30 * 30 >= cutoffs.get(day, CUTOFF) and flattened != day:
            events.setdefault(i, "flatten")
            flattened = day
        previous = day
    return events


def long_exit(index, sessions, entry_time, high, low, risk_reward=1.0):
    """Attached stop acts first, then session exit, then any previously confirmed close."""
    entry = epoch(entry_time)
    start = index.minute_epoch.searchsorted(entry - entry % 60)
    assert index.minute_epoch[start] == entry - entry % 60
    assert any(ts == entry and bid >= high for ts, bid in index.quotes(start, start + 1))
    target = high + risk_reward * (high - low)
    first_bar = index.starts.searchsorted(start, side="right") - 1
    confirmed = False
    for j in range(first_bar, len(index.starts)):
        first, end = index.starts[j], index.ends[j]
        for i in range(max(first, start), end):
            if i != first and i != end - 1 and index.b["l"][i] > low:
                continue
            quotes = list(index.quotes(i, i + 1))
            for k, (ts, bid) in enumerate(quotes):
                if ts < entry:
                    continue
                if ts > entry and bid <= low:
                    return ts, low, "sl"
                if i == first and k == 0:
                    if first in sessions:
                        return ts, bid, sessions[first]
                    if confirmed:
                        return ts, bid, "target"
            if i == end - 1:
                ts, bid = quotes[-1]
                confirmed = ts > entry and bid >= target
    return ts, bid, "end_of_data"


def build_third(index, original, shorts):
    parents = original.loc[original.reason.eq("sl")].copy()
    parents["stop_minute"] = parents.exit_time.dt.floor("min")
    shorts = shorts.assign(stop_minute=shorts.entry_time.dt.floor("min"))
    pairs = parents.merge(shorts, on="stop_minute", validate="one_to_one", suffixes=("_1", "_2"))
    assert len(pairs) == len(parents) == len(shorts)
    np.testing.assert_array_equal(pairs.sl, pairs.fill_2)
    # Look up the actual signal bar preceding the submission, even when the
    # original pending order waited several bars to fill.
    minutes = pairs.submitted.to_numpy("datetime64[m]").astype("int64") * 60
    slots = index.minute_epoch[index.starts] // 1800
    j = slots.searchsorted(minutes // 1800)
    np.testing.assert_array_equal(slots[j], minutes // 1800)
    signals = index.ohlc[j - 1]
    assert (j > 0).all() and (signals[:, 3] < signals[:, 0]).all()
    np.testing.assert_array_equal(signals[:, 1], pairs.fill_1)
    np.testing.assert_array_equal(signals[:, 2], pairs.sl)
    failed = pairs.loc[pairs.kind.eq("s")]
    np.testing.assert_array_equal(failed.exit_price_2, failed.fill_1)
    sessions = session_exits(index, load_cutoffs())
    trades = []
    for r in failed.itertuples():
        high, low = r.fill_1, r.sl
        ts, price, reason = long_exit(index, sessions, r.exit_time_2, high, low)
        net = (price - high) * POINT_VALUE - COST
        trades.append(dict(signal_submitted=r.submitted, first_entry=r.entry_time_1, short_entry=r.entry_time_2,
                           entry_time=r.exit_time_2, fill=high, sl=low, target=high + (high - low),
                           exit_time=pd.Timestamp(ts, unit="s"), exit_price=price, reason=reason,
                           net_dollars=net, sequence_net=r.net_dollars_1 + r.net_dollars_2 + net))
    return pd.DataFrame(trades)


def chart(daily):
    equity = daily.loc["2016":, ["original", "short", "third"]].cumsum()
    dd = equity - equity.cummax().clip(lower=0)
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True, layout="constrained",
                             height_ratios=(1.65, 1))
    for col, label, color in [("original", "1 · Original long", "#18547a"), ("short", "2 · Reversal short", "#ac4a20"),
                              ("third", "3 · Second breakout long", "#267552")]:
        axes[0].plot(equity[col], label=label, color=color, lw=1.2)
        axes[1].plot(dd[col], color=color, lw=1)
    axes[0].set_title("Three independent RTL accounts | January 2016 – September 2026", loc="left")
    axes[0].legend(frameon=False)
    for ax, label in zip(axes, ["Cumulative net P&L ($)", "Daily-close drawdown ($)"]):
        ax.set_ylabel(label)
        ax.grid(axis="y", alpha=.2)
        ax.axhline(0, color="gray", lw=.65)
    fig.savefig(OUT / "equity.png", dpi=150)
    plt.close(fig)


def main():
    original = pd.read_csv(FIRST_TWO / "original_trades.csv", parse_dates=["submitted", "entry_time", "exit_time"])
    short = pd.read_csv(NATIVE / "verified_shorts.csv", parse_dates=["entry_time", "exit_time"])
    index = load_quote_index()
    third = build_third(index, original, short)
    assert third.exit_time.ge(third.entry_time).all() and third.exit_time.lt(END).all()
    OUT.mkdir(exist_ok=True)
    third.to_csv(OUT / "third_leg_trades.csv", index=False, float_format="%.2f")
    dates = pd.to_datetime(np.unique(index.b["day"]), unit="D")
    daily = pd.DataFrame(index=dates[(dates >= original.entry_time.min().normalize()) & (dates < END)])
    for name, book in [("original", original), ("short", short), ("third", third)]:
        pnl = book.groupby(book.exit_time.dt.normalize()).net_dollars.sum()
        daily[name] = pnl.reindex(daily.index, fill_value=0)
        assert np.isclose(daily[name].sum(), book.net_dollars.sum())
    daily["first_two"] = daily.original + daily.short
    daily["all_three"] = daily.first_two + daily.third
    daily.to_csv(OUT / "daily_pnl.csv", index_label="date", float_format="%.2f")
    rows = []
    for era, (start, end) in {"full": ("2010", END), **PERIODS}.items():
        p = daily[(daily.index >= start) & (daily.index < end)]
        t = third[third.exit_time.ge(start) & third.exit_time.lt(end)]
        net = t.net_dollars
        rows.append(dict(period=era, third_trades=len(t), third_wins=net.gt(0).sum(),
                         third_win_pct=100 * net.gt(0).mean(), third_pf=net[net > 0].sum() / -net[net < 0].sum(),
                         targets=t.reason.eq("target").sum(), stops=t.reason.eq("sl").sum(),
                         sequence_profitable=t.sequence_net.gt(0).sum(),
                         **{col + "_net": p[col].sum() for col in p},
                         **{col + "_dd": max_dd(p[col]) for col in p}))
    summary = pd.DataFrame(rows)
    summary.to_csv(OUT / "summary.csv", index=False, float_format="%.6f")
    chart(daily)
    print(summary.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
