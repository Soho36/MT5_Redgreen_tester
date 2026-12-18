"""Replay GG 1R with a strict one-bar outside signal on the December 5 NQ build."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_portfolios import FEE, drawdown, mark_leg

RUN = study.ROOT / "Reports/gg_engulfing_20261218"


def m30(bars):
    slots = bars["day"] * 48 + bars["minute"] // 30
    first = np.flatnonzero(np.r_[True, np.diff(slots) != 0])
    last = np.r_[first[1:] - 1, len(slots) - 1]
    return pd.DataFrame(dict(o=bars["o"][first], h=np.maximum.reduceat(bars["h"], first),
                             l=np.minimum.reduceat(bars["l"], first), c=bars["c"][last]),
                        index=slots[first])


def engulfing(chart):
    """Previous available M30 candle, regardless of colour. Ties fail."""
    return (chart.c > chart.o) & (chart.h > chart.h.shift()) & (chart.l < chart.l.shift())


def replay(bars, chart, skips=None, cap=study.CAP):
    trades, _ = engine.simulate_m30_ea(bars, signal="green", rr=1.0, cutoffs=engine.load_cutoffs(),
                                       signal_skips=skips, candle_range=cap)
    for col in ("submitted", "entry_time", "exit_time"):
        trades[col] = pd.to_datetime(trades[col])
    trades = trades.loc[trades.reason.ne("end_of_data")].copy()
    trades["session"] = trades.submitted.dt.normalize()
    trades["gross"] = (trades.exit_price - trades.fill) * study.POINT
    trades["net"] = trades.gross - 2 * FEE / 100

    # A pending order can fill later. Identify the signal by submission, not fill.
    i = chart.index.get_indexer(study.minutes(trades.submitted) // 30) - 1
    assert (i >= 1).all()
    signal, prior = chart.iloc[i], chart.iloc[i - 1]
    np.testing.assert_array_equal(signal.h, trades.fill)
    np.testing.assert_array_equal(signal.l, trades.sl)
    assert (signal.c > signal.o).all()
    if skips is not None:
        assert (trades.fill.to_numpy() > prior.h.to_numpy()).all()
        assert (trades.sl.to_numpy() < prior.l.to_numpy()).all()
    trades["prior_color"] = np.sign(prior.c - prior.o).map({-1: "red", 0: "doji", 1: "green"}).to_numpy()
    return trades


def summarize(t, minutes, quotes):
    gross, sides = mark_leg(t, minutes, quotes)
    equity = gross - FEE * sides
    dd = drawdown(equity)[0] / 100
    net = equity[-1] / 100
    assert net == round(t.net.sum(), 2)
    return dict(trades=len(t), net=net, equity_dd=dd, net_dd=net / dd, win_pct=100 * t.net.gt(0).mean(),
                pf=t.net[t.net > 0].sum() / -t.net[t.net < 0].sum(), avg_net=t.net.mean(),
                avg_risk_pts=(t.fill - t.sl).mean())


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    chart = m30(bars)
    skips = set(chart.index[~engulfing(chart)])
    base = replay(bars, chart)
    print("Native GG matches:", study.check_native(base, 1.0), study.check_report(base, ("GG", 1.0)))
    filtered = replay(bars, chart, skips)
    minutes = bars["day"] * 1440 + bars["minute"]
    rows = []
    for period in study.PERIODS:
        start, stop = study.PERIODS[period]
        lo, hi = minutes.searchsorted(np.array([start, stop], dtype="datetime64[m]").astype(np.int64))
        quotes = replay_quotes({k: v[lo:hi] for k, v in bars.items()})
        for name, t in (("GG", base), ("Engulfing", filtered)):
            p = study.period(t, period)
            rows.append(dict(period=period, strategy=name, **summarize(p, minutes[lo:hi], quotes)))
    summary = pd.DataFrame(rows)
    print(summary.round(3).to_string(index=False))
    recent = study.period(filtered, study.MAIN[-1])
    regular = study.period(base, study.MAIN[-1])
    shared = recent.submitted.isin(regular.submitted)
    cols = ["submitted", "entry_time", "fill", "sl", "exit_time", "exit_price", "gross"]
    pd.testing.assert_frame_equal(recent.loc[shared, cols].reset_index(drop=True),
                                  regular.loc[regular.submitted.isin(recent.submitted), cols].reset_index(drop=True))
    print("Recent engulfing trades by overlap with regular GG")
    print(recent.groupby(shared.rename("shared")).net.agg(["size", "sum"]).round(2))
    print("Recent engulfing trades by preceding candle")
    print(recent.groupby("prior_color").net.agg(["size", "sum"]).round(2))
    RUN.mkdir(parents=True, exist_ok=True)
    summary.to_csv(RUN / "summary.csv", index=False)
    for name, t in (("gg", base), ("engulfing", filtered)):
        t.to_csv(RUN / f"{name}.csv", index=False)
        yearly = t.groupby(t.session.dt.year).net.agg(["size", "sum"]).round(2)
        yearly.to_csv(RUN / f"{name}_yearly.csv", index_label="year")


if __name__ == "__main__":
    main()
