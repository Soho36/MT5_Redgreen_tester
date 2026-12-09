"""Pair each stopped baseline RTL long with its own independently managed short."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd

import analyze_rtl_vwap_cross as ref
import rtl_weekly_engine as rtl
from compare_pullback_targets import check_native
from rtl_stop_reversal import COST, POINT_VALUE, PROJECT_ROOT, TICK, simulate
from verify_rtl_failed_breakout_short import digest, load_quote_index

OUT = PROJECT_ROOT / "Reports/rtl_independent_reversals_20261209"
DOC = PROJECT_ROOT / "docs/baseline/rtl-stop-reversal"
END = pd.Timestamp("2026-10-01")


def replay_shorts(index, parents, cutoffs):
    bars = index.b
    day, minute, date = (bars[k] for k in ("day", "minute", "date"))
    o, h, l, c = (bars[k] for k in "ohlc")
    starts, ends = index.starts, index.ends
    is_close = np.zeros(len(o), dtype=bool)
    is_close[ends - 1] = True
    flatten = {}
    prev_day = last_flat = None
    for i in starts:
        if prev_day is not None and date[i] != prev_day and last_flat != prev_day:
            flatten[i] = "fallback"
        if minute[i] // 30 * 30 >= cutoffs.get(date[i], rtl.CUTOFF) and last_flat != date[i]:
            flatten.setdefault(i, "flatten")
            last_flat = date[i]
        prev_day = date[i]

    trades = []
    for row in parents.itertuples():
        start_time = row.exit_time
        epoch = int(start_time.timestamp()) if start_time.tz is not None else start_time.value // 10**9
        start = index.minute_epoch.searchsorted(epoch - epoch % 60)
        assert index.minute_epoch[start] == epoch - epoch % 60
        entry_k = rtl.TICK_SECONDS.index(epoch % 60)
        fill, stop = row.exit_price, row.fill
        target = 2 * fill - stop
        for i in range(start, len(o)):
            # An existing stop acts on the opening quote before a session flatten.
            # Only quotes strictly after this short's entry can hit its stop.
            can_flatten = i in flatten and (i != start or entry_k == 0)
            if h[i] >= stop or can_flatten:
                prices = rtl.path(o[i], h[i], l[i], c[i], index.lowfirst[i])
                hit = next((k for k, price in enumerate(prices)
                            if price >= stop and (i > start or k > entry_k)), None)
                if can_flatten and hit != 0:
                    k, price, reason = 0, o[i] + TICK, flatten[i]
                    break
                if hit is not None:
                    k, price, reason = hit, stop, "sl"
                    break
            if is_close[i] and c[i] <= target and (i > start or entry_k < 3):
                k, price, reason = 3, c[i], "target"
                break
        else:
            i, k, price, reason = len(o) - 1, 3, c[-1] + TICK, "end_of_data"
        trades.append(dict(parent_entry=row.entry_time, entry_time=start_time, fill=fill, sl=stop,
                           target=target, exit_time=rtl.stamp(day[i], minute[i], k),
                           exit_price=price, reason=reason, net_dollars=(fill - price) * POINT_VALUE - COST))
    return pd.DataFrame(trades)


def underwater_episodes(daily):
    """Measure shorts from original peak to trough, and separately to recovery."""
    eq = daily.cumsum()
    episodes = []
    peak_date = None
    peak = peak_short = 0
    active = None
    for date, original, short in eq.itertuples():
        if original >= peak:
            if active is not None:
                active.update(recovery=date, short_to_recovery=short - peak_short)
                episodes.append(active)
                active = None
            peak_date, peak, peak_short = date, original, short
        elif active is None or original - peak < active["original_drop"]:
            active = dict(peak=peak_date, trough=date, original_drop=original - peak,
                          short_to_trough=short - peak_short, recovery=pd.NaT, short_to_recovery=np.nan)
    if active is not None:
        episodes.append(active)
    return pd.DataFrame(episodes).sort_values("original_drop").reset_index(drop=True)


def chart(daily, episodes, path, title):
    eq = daily.cumsum() / 100
    dd = eq - eq.cummax().clip(lower=0)
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 6.7), sharex=True, height_ratios=(1.65, 1),
                               layout="constrained")
    colors = {"original": "#18547a", "reversed": "#ac4a20"}
    for col, label in [("original", "Original · longs only"), ("reversed", "Reversed · shorts only")]:
        a.plot(eq.index, eq[col], label=label, color=colors[col], lw=1.35)
        b.plot(dd.index, dd[col], color=colors[col], lw=1)
    for ax in (a, b):
        for row in episodes.head(5).itertuples():
            left = daily.index[0] if pd.isna(row.peak) else row.peak
            ax.axvspan(left, row.trough, color="#a89878", alpha=.20, lw=0)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.axhline(0, color="#607078", lw=.65)
        ax.grid(axis="y", alpha=.2)
        ax.spines[["top", "right"]].set_visible(False)
    a.set_title("Independent RTL equity  |  " + title, loc="left", weight="bold", fontsize=15)
    a.set_ylabel("Cumulative net P&L ($)")
    b.set_ylabel("Daily-close drawdown ($)")
    b.set_xlabel("Shading marks the five largest Original peak-to-trough declines")
    a.legend(frameon=False, loc="upper left")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    spec = ref.INSTRUMENTS["NQ"]
    report = ref.run_paths(spec)["report"]
    for path in (report, spec["minutes"]):
        assert digest(path) == ref.FROZEN[path], path
    native = ref.parse_report(report, spec["symbol"])
    index = load_quote_index()
    cutoffs = rtl.load_cutoffs()
    long = simulate(index, cutoffs, "baseline", native.submitted.min().to_datetime64())
    check_native(long, native)
    assert len(long) == len(native) and long.side.eq("long").all()
    long["net_dollars"] = (long.exit_price - long.fill) * POINT_VALUE - COST
    parents = long.loc[long.reason.eq("sl")]
    short = replay_shorts(index, parents, cutoffs)
    assert parents.exit_time.is_unique
    for child, parent in (("entry_time", "exit_time"), ("fill", "sl"), ("sl", "fill")):
        np.testing.assert_array_equal(short[child], parents[parent])
    assert short.exit_time.ge(short.entry_time).all()

    # Cross-check the independent scanner against the event-driven combined run wherever
    # the original trigger also trades there. Other original stops still get their own short.
    both = simulate(index, cutoffs, "exact_close", native.submitted.min().to_datetime64())
    key = ["entry_time", "fill", "sl"]
    matched = both[both.side.eq("short")].merge(short, on=key, validate="one_to_one")
    assert len(matched)
    for col in ("exit_time", "exit_price", "reason"):
        np.testing.assert_array_equal(matched[col + "_x"], matched[col + "_y"])

    OUT.mkdir(parents=True, exist_ok=True)
    dates = pd.to_datetime(np.unique(index.b["day"]), unit="D")
    dates = dates[(dates >= long.entry_time.min().normalize()) & (dates < END)]
    daily = pd.DataFrame(index=dates)
    for name, book in [("original", long), ("reversed", short)]:
        book = book[book.exit_time.lt(END)]
        book.to_csv(OUT / (name + "_trades.csv"), index=False)
        cents = book.net_dollars.mul(100).round().astype("int64")
        daily[name] = cents.groupby(book.exit_time.dt.normalize()).sum().reindex(dates, fill_value=0)
        assert daily[name].sum() == cents.sum()
    full = pd.concat([daily.add_suffix("_pnl"), daily.cumsum().add_suffix("_equity")], axis=1)
    full.div(100).to_csv(OUT / "daily_equity.csv", index_label="date", float_format="%.2f")
    summaries = []
    for label, p in [("full", daily), ("2016_onward", daily.loc["2016":]),
                     ("2016_19", daily.loc["2016":"2019"]), ("2020_onward", daily.loc["2020":])]:
        episodes = underwater_episodes(p)
        equity = p.cumsum()
        dd = equity - equity.cummax().clip(lower=0)
        total = equity.sum(axis=1)
        deep = dd.le(dd.quantile(.10))
        summaries.append(dict(period=label, sessions=len(p), original_net=equity.original.iloc[-1]/100,
                              reversed_net=equity.reversed.iloc[-1]/100, original_dd=-dd.original.min()/100,
                              reversed_dd=-dd.reversed.min()/100, combined_dd=(total.cummax().clip(lower=0)-total).max()/100,
                              daily_pnl_corr=p.original.corr(p.reversed), original_deep_days=deep.original.sum(),
                              both_deep_days=deep.all(axis=1).sum(), underwater_episodes=len(episodes),
                              short_positive_top10=episodes.head(10).short_to_trough.gt(0).sum()))
        if label in ("full", "2016_onward"):
            chart(p, episodes, DOC / ("equity_" + label + ".png"),
                  "June 2010 – September 2026" if label == "full" else "January 2016 – September 2026")
            cols = ["original_drop", "short_to_trough", "short_to_recovery"]
            episodes[cols] = episodes[cols].div(100)
            episodes.to_csv(OUT / ("drawdowns_" + label + ".csv"), index=False, float_format="%.2f")
    result = pd.DataFrame(summaries)
    result.to_csv(OUT / "summary.csv", index=False, float_format="%.6f")
    print(result.round(3).to_string(index=False))
    print("Native longs matched:", len(native), "shorts independently cross-checked:", len(matched))
    # Positions opened and closed at the same timestamp do not add sustained exposure.
    events = pd.concat([pd.Series(1, index=short.entry_time), pd.Series(-1, index=short.exit_time)])
    print("All stop triggers:", len(short), "peak simultaneous shorts:", events.groupby(level=0).sum().cumsum().max())


if __name__ == "__main__":
    main()
