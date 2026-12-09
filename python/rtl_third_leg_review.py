"""Review the third RTL leg from its saved ledgers.

Measures each leg per unit of risk, where the third leg's dollars came from, its cost and slippage
sensitivity, and the combined equity of one, two and three accounts (original long, + reversal short,
+ third long), including what the added accounts did during the original's deepest declines.
Run `python python/rtl_third_leg.py` first; this script only reads its outputs.
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd

from analyze_rtl_vwap import max_dd
from project_paths import PROJECT_ROOT
from rtl_sell_limit_fade import TICK
from rtl_third_leg import COST, END, FIRST_TWO, NATIVE, OUT, PERIODS, POINT_VALUE

DOC = PROJECT_ROOT / "docs/baseline/rtl-stop-reversal"
WINDOWS = {"full": ("2010-01-01", END), **PERIODS}
LEGS = {"original": "original long", "short": "reversal short", "third": "third long"}
BOOKS = {"original": "1 account: original long", "first_two": "2 accounts: + reversal short",
         "all_three": "3 accounts: + third long"}
ACCOUNTS = {"original": 1, "first_two": 2, "all_three": 3}
# Checked for colour-blind separation (worst simulated pair 12.6, normal vision 23.0, OKLab x100).
COLORS = {"original": "#257de0", "first_two": "#f47230", "all_three": "#00b894"}
INK, SHADE = "#30363b", "#a89878"


def load():
    times = ["entry_time", "exit_time"]
    daily = pd.read_csv(OUT / "daily_pnl.csv", parse_dates=["date"], index_col="date")
    original = pd.read_csv(FIRST_TWO / "original_trades.csv", parse_dates=times)
    short = pd.read_csv(NATIVE / "verified_shorts.csv", parse_dates=times)
    third = pd.read_csv(OUT / "third_leg_trades.csv", parse_dates=times)
    # Every leg risks its signal candle's range. A short's parent is the long that stopped at its entry.
    parents = original.loc[original.reason.eq("sl"), ["exit_time", "fill"]]
    parents = parents.assign(minute=parents.exit_time.dt.floor("min")).drop(columns="exit_time")
    paired = short.assign(minute=short.entry_time.dt.floor("min")).merge(
        parents, on="minute", validate="one_to_one", suffixes=("", "_parent"))
    assert len(paired) == len(short)
    short = paired.assign(risk=paired.fill_parent - paired.fill, move=paired.fill - paired.exit_price,
                          stop_exit=paired.kind.eq("s"))
    original = original.assign(risk=original.fill - original.sl, move=original.exit_price - original.fill,
                               stop_exit=original.reason.eq("sl"))
    third = third.assign(risk=third.fill - third.sl, move=third.exit_price - third.fill,
                         stop_exit=third.reason.eq("sl"))
    legs = {"original": original, "short": short, "third": third}
    for name, book in legs.items():
        assert (book.risk > 0).all()
        assert np.isclose(daily[name].sum(), book.net_dollars.sum()), name
        assert np.allclose(book.move * POINT_VALUE - COST, book.net_dollars, atol=0.006), name
        book["R"] = book.move / book.risk
        book["risk_dollars"] = book.risk * POINT_VALUE
        book["day"] = book.exit_time.dt.normalize()
    return daily, legs


def in_window(frame, start, end, column=None):
    when = frame.index if column is None else frame[column]
    return frame.loc[(when >= start) & (when < end)]


def clustered_mean(values, days):
    """Mean per trade with a 95% interval that treats each exit day as one draw."""
    g = pd.DataFrame({"v": np.asarray(values, float), "d": np.asarray(days)}).groupby("d").v.agg(["sum", "count"])
    n, k = g["count"].sum(), len(g)
    mean = g["sum"].sum() / n
    se = math.sqrt(((g["sum"] - mean * g["count"]) ** 2).sum() * k / (k - 1)) / n
    return mean, se


def chi2_sf(q, df):
    """Upper tail of the chi-square distribution (series for the regularized lower gamma)."""
    a, x = df / 2, q / 2
    term = total = 1 / a
    n = 0
    while term > 1e-15 * total:
        n += 1
        term *= x / (a + n)
        total += term
    return 1 - total * math.exp(-x + a * math.log(x) - math.lgamma(a))


def r_per_trade(legs):
    rows = []
    for era, (start, end) in WINDOWS.items():
        for name, book in legs.items():
            t = in_window(book, start, end, "exit_time")
            mean, se = clustered_mean(t.R, t.day)
            rows.append(dict(period=era, leg=name, trades=len(t), R_gross=mean, R_low=mean - 1.96 * se,
                             R_high=mean + 1.96 * se, median_risk_dollars=t.risk_dollars.median(),
                             cost_pct_of_median_risk=100 * COST / t.risk_dollars.median(), net=t.net_dollars.sum()))
    return pd.DataFrame(rows)


def by_year(legs):
    third, original = legs["third"], legs["original"]
    rows = []
    for year, t in third.groupby(third.exit_time.dt.year):
        o = original.loc[original.exit_time.dt.year.eq(year)]
        mean, se = clustered_mean(t.R, t.day)
        rows.append(dict(year=year, third_trades=len(t), third_net=t.net_dollars.sum(),
                         third_win_pct=100 * t.net_dollars.gt(0).mean(), third_R=mean, third_R_se=se,
                         third_median_risk=t.risk_dollars.median(), original_net=o.net_dollars.sum(),
                         original_R=o.R.mean()))
    years = pd.DataFrame(rows)
    recent = years.loc[years.year.ge(2016)]
    w = 1 / recent.third_R_se ** 2
    pooled = (recent.third_R * w).sum() / w.sum()
    q = float(((recent.third_R - pooled) ** 2 * w).sum())
    test = dict(years=len(recent), pooled_R=pooled, Q=q, p=chi2_sf(q, len(recent) - 1))
    return years, test


def expected_at_average(third):
    """What the third leg's real trades would have made at their 2016-Sep 2026 average R."""
    average = in_window(third, "2016-01-01", END, "exit_time").R.mean()
    last_year = pd.Timestamp(END) - pd.DateOffset(years=1)
    rows = []
    for label, start in [("2020-26", "2020-01-01"), ("last 12 months", last_year)]:
        t = in_window(third, start, END, "exit_time")
        rows.append(dict(window=label, trades=len(t), actual=t.net_dollars.sum(), average_R=average,
                         at_average_R=(average * t.risk_dollars - COST).sum(), mean_risk=t.risk_dollars.mean()))
    return pd.DataFrame(rows)


def stacking(third):
    t = third.sort_values("entry_time")
    entry, exit_ = t.entry_time.to_numpy(), t.exit_time.to_numpy()
    open_at = np.array([((entry[:i] <= entry[i]) & (exit_[:i] > entry[i])).sum() + 1 for i in range(len(t))])
    stacked = pd.Series(open_at > 1, index=t.index)
    rows = []
    for era, (start, end) in WINDOWS.items():
        m = (t.exit_time >= start) & (t.exit_time < end)
        rows.append(dict(period=era, trades=int(m.sum()), stacked=int((m & stacked).sum()),
                         stacked_net=t.net_dollars[m & stacked].sum(), max_open=int(open_at[m.to_numpy()].max())))
    return pd.DataFrame(rows)


def books_from(daily_legs):
    out = daily_legs[list(LEGS)].copy()
    out["first_two"] = out.original + out.short
    out["all_three"] = out.first_two + out.third
    return out


def slippage(daily, legs, ticks=1):
    """Charge `ticks` on every stop-order fill: all entries, and exits at the stop."""
    slipped = pd.DataFrame(index=daily.index)
    for name, book in legs.items():
        cost = ticks * TICK * POINT_VALUE * (1 + book.stop_exit.astype(float))
        slipped[name] = (book.net_dollars - cost).groupby(book.day).sum().reindex(daily.index, fill_value=0)
    slipped = books_from(slipped)
    rows = []
    for era, (start, end) in WINDOWS.items():
        for col in list(LEGS) + ["first_two", "all_three"]:
            base, slip = in_window(daily[col], start, end), in_window(slipped[col], start, end)
            months = (pd.Timestamp(end) - base.index[0]).days / 30.4375
            net, dd = slip.sum(), max_dd(slip)
            rows.append(dict(period=era, book=col, ticks=ticks, net=base.sum(), net_slipped=net,
                             dd=max_dd(base), dd_slipped=dd,
                             dd_months_slipped=dd / (net / months) if net > 0 else np.nan))
    return pd.DataFrame(rows)


def longest_below_high(pnl):
    """Longest calendar stretch below a previous high, counting the window's starting balance."""
    equity = pnl.cumsum()
    peak, peak_date, longest = 0.0, equity.index[0], pd.Timedelta(0)
    for date, value in equity.items():
        if value >= peak:
            peak, peak_date = value, date
        longest = max(longest, date - peak_date)
    return longest.days


def smoothing(daily):
    rows = []
    for era, (start, end) in WINDOWS.items():
        p = in_window(daily, start, end)
        months = (pd.Timestamp(end) - p.index[0]).days / 30.4375
        monthly = p.groupby(p.index.to_period("M")).sum()
        for col in BOOKS:
            net, dd = p[col].sum(), max_dd(p[col])
            rows.append(dict(period=era, book=col, accounts=ACCOUNTS[col], net=net, max_dd=dd,
                             dd_months_of_profit=dd / (net / months) if net > 0 else np.nan,
                             longest_below_high_days=longest_below_high(p[col]),
                             losing_months_pct=100 * monthly[col].lt(0).mean(), worst_month=monthly[col].min(),
                             net_per_account=net / ACCOUNTS[col], dd_per_account=dd / ACCOUNTS[col]))
    return pd.DataFrame(rows)


def declines(equity):
    """Peak-to-trough declines; each runs from a high until equity regains it. Starts from zero."""
    rows, peak, peak_date, active = [], 0.0, pd.NaT, None
    for date, value in equity.items():
        if value >= peak:
            if active is not None:
                rows.append(dict(active, recovery=date))
                active = None
            peak, peak_date = value, date
        elif active is None or value - peak < active["drop"]:
            active = dict(peak=peak_date, trough=date, drop=value - peak)
    if active is not None:
        rows.append(dict(active, recovery=pd.NaT))
    return pd.DataFrame(rows).sort_values("drop").reset_index(drop=True)


def changes(p, episodes, n):
    """Each leg's and book's change from the episode's peak close to its trough close."""
    equity = p.cumsum()
    rows = []
    for e in episodes.head(n).itertuples():
        before = equity.loc[e.peak] if not pd.isna(e.peak) else pd.Series(0.0, index=equity.columns)
        rows.append(dict(peak=e.peak, trough=e.trough, recovery=e.recovery,
                         **(equity.loc[e.trough] - before).to_dict()))
    return pd.DataFrame(rows)


def place_labels(ax, ends, label_x, gap):
    """Labels in text ink right of each line end, nudged apart with a thin leader when ends are close."""
    placed, last = {}, -np.inf
    for col in sorted(ends, key=lambda c: ends[c][1]):
        placed[col] = max(ends[col][1], last + gap)
        last = placed[col]
    for col, (x, y, text) in ends.items():
        nudged = abs(placed[col] - y) > 1e-9
        ax.annotate(text, xy=(x, y), xytext=(label_x, placed[col]), va="center", ha="left", fontsize=9.5,
                    color=INK, arrowprops=dict(arrowstyle="-", color="#9aa3a8", lw=.6, shrinkA=2, shrinkB=0)
                    if nudged else None)


def chart(p, episodes, path, title):
    equity = p[list(BOOKS)].cumsum()
    dd = equity - equity.cummax().clip(lower=0)
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 6.9), sharex=True, height_ratios=(1.65, 1),
                               layout="constrained")
    for ax in (a, b):
        for e in episodes.head(5).itertuples():
            ax.axvspan(p.index[0] if pd.isna(e.peak) else e.peak, e.trough, color=SHADE, alpha=.2, lw=0)
    for col, label in BOOKS.items():
        a.plot(equity.index, equity[col], color=COLORS[col], lw=1.1, label=label,
               solid_joinstyle="round", solid_capstyle="round")
        b.plot(dd.index, dd[col], color=COLORS[col], lw=.9, solid_joinstyle="round")
    span = equity.index[-1] - equity.index[0]
    a.set_xlim(equity.index[0] - span * .01, equity.index[-1] + span * .115)
    low, high = equity.min().min(), equity.max().max()
    ends = {col: (equity.index[-1], equity[col].iloc[-1],
                  f"{ACCOUNTS[col]} account{'s' if ACCOUNTS[col] > 1 else ''}  ${equity[col].iloc[-1]:,.0f}")
            for col in BOOKS}
    place_labels(a, ends, equity.index[-1] + span * .012, gap=(high - low) * .06)
    for ax in (a, b):
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.axhline(0, color="#607078", lw=.65)
        ax.grid(axis="y", color="#d9dee1", lw=.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#9aa3a8")
        ax.tick_params(colors=INK, labelsize=9.5)
    a.set_title("Original RTL alone and with the reversal accounts  |  " + title, loc="left", weight="bold",
                fontsize=15, color=INK)
    a.set_ylabel("Cumulative net P&L ($)", color=INK)
    b.set_ylabel("Daily-close drawdown ($)", color=INK)
    b.set_xlabel("Each account trades one MNQ. Shading marks the original long's five largest declines.",
                 color=INK)
    a.legend(frameon=False, loc="upper left", labelcolor=INK)
    fig.canvas.draw()  # the label room on the right must not get year ticks past the data
    limits = b.get_xlim()
    b.set_xticks([t for t in b.get_xticks() if limits[0] <= t <= mdates.date2num(equity.index[-1])])
    b.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    b.set_xlim(limits)
    for target in (OUT / path, DOC / path):
        fig.savefig(target, dpi=160)
    plt.close(fig)


def money(x):
    return f"{x:,.0f}"


def main():
    daily, legs = load()
    assert np.allclose(daily.first_two, daily.original + daily.short)
    assert np.allclose(daily.all_three, daily.first_two + daily.third)

    r = r_per_trade(legs)
    r.to_csv(OUT / "review_r_per_trade.csv", index=False, float_format="%.4f")
    years, test = by_year(legs)
    years.to_csv(OUT / "review_by_year.csv", index=False, float_format="%.4f")
    expected = expected_at_average(legs["third"])
    stacked = stacking(legs["third"])
    slip = slippage(daily, legs)
    slip.to_csv(OUT / "review_slippage.csv", index=False, float_format="%.2f")
    smooth = smoothing(daily)
    smooth.to_csv(OUT / "review_smoothing.csv", index=False, float_format="%.2f")

    cols = list(LEGS) + ["first_two", "all_three"]
    for era, n in [("2016-26", 10), ("full", 10)]:
        p = in_window(daily, *WINDOWS[era])
        episodes = declines(p.original.cumsum())
        table = changes(p[cols], episodes, n)
        table.to_csv(OUT / f"review_original_declines_{era}.csv", index=False, float_format="%.2f")
        print(f"\n== Original's {n} deepest declines, {era}")
        print(table.round(dict.fromkeys(cols, 0)).to_string(index=False))
        top = table.head(n)
        print(f"   three accounts fell less than the original in {int((top.all_three > top.original).sum())} of {n}; "
              f"rose in {int((top.all_three > 0).sum())}; added legs over all {n}: short {money(top.short.sum())}, "
              f"third {money(top.third.sum())} against original {money(top.original.sum())}")
        own = changes(p[cols], declines(p.all_three.cumsum()), 5)
        own.to_csv(OUT / f"review_combined_declines_{era}.csv", index=False, float_format="%.2f")
        print(f"== Three-account book's own 5 deepest declines, {era}")
        print(own.round(dict.fromkeys(cols, 0)).to_string(index=False))
        chart(p, episodes, f"equity_combined_{'2016_onward' if era == '2016-26' else 'full'}.png",
              "January 2016 – September 2026" if era == "2016-26" else "June 2010 – September 2026")

    pd.set_option("display.width", 200)
    print("\n== Gross R per trade (95% interval clustered by exit day)")
    print(r.round(3).to_string(index=False))
    print("\n== Third leg by year")
    print(years.round(3).to_string(index=False))
    print(f"   2016-26 yearly R spread vs one constant edge: pooled {test['pooled_R']:+.3f}, Q {test['Q']:.1f} "
          f"on {test['years'] - 1} df, p {test['p']:.2f}")
    print(expected.round(3).to_string(index=False))
    print("\n== Stacked third longs")
    print(stacked.round(2).to_string(index=False))
    print("\n== One tick on every stop-order fill")
    print(slip.round(0).to_string(index=False))
    print("\n== Smoothing")
    print(smooth.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
