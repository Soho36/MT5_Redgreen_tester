"""Replay GG 1R with just one change. A green signal must follow a red M30 bar."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_portfolios import FEE, drawdown, mark_leg
from verify_rtl_gg_independent import ledger

RUN = study.ROOT / "Reports/gg_after_red"
ARMS = ("GG", "GG after red")


def rejected_greens(bars):
    """Use consecutive chart candles, including those outside the entry window."""
    slots = bars["day"] * 48 + bars["minute"] // 30
    first = np.flatnonzero(np.r_[True, np.diff(slots) != 0])
    opens = bars["o"][first]
    closes = bars["c"][np.r_[first[1:] - 1, len(slots) - 1]]
    after_red = np.r_[False, closes[:-1] < opens[:-1]]
    return set(slots[first][(closes > opens) & ~after_red])


def replay(bars, cutoffs, skips=None):
    trades, _ = engine.simulate_m30_ea(bars, rr=1.0, signal="green", cutoffs=cutoffs,
                                       candle_range=study.CAP, signal_skips=skips)
    trades = trades.loc[trades.reason.ne("end_of_data")].copy()
    trades["session"] = trades.submitted.dt.normalize()
    trades["gross"] = (trades.exit_price - trades.fill) * study.POINT
    trades["net"] = trades.gross - 2 * FEE / 100
    return trades


def check_control(trades):
    for tag, period in zip(("early", "recent"), study.MAIN):
        native = ledger(tag)
        native = native.loc[native.strategy.eq("GG")]
        ref = study.period(trades, period)
        for col in ("submitted", "entry_time", "exit_time"):
            stamp = pd.to_datetime(native[col], unit="s")
            np.testing.assert_array_equal(stamp.dt.floor("min"), ref[col].dt.floor("min"))
        for col in ("fill", "sl", "exit_price", "reason", "gross"):
            np.testing.assert_array_equal(native[col], ref[col])
        np.testing.assert_allclose(native.net, ref.net, atol=1e-8, rtol=0)
        print(f"{period} matched {len(ref):,} native GG trades", flush=True)


def check_signals(bars, trades):
    """Rebuild OHLC independently and audit the bars before order submission."""
    minutes = bars["day"] * 1440 + bars["minute"]
    chart = pd.DataFrame({k: bars[k] for k in "ohlc"}).groupby(minutes // 30).agg(
        {"o": "first", "h": "max", "l": "min", "c": "last"})
    i = chart.index.get_indexer(study.minutes(trades.submitted) // 30)
    assert (i >= 2).all()
    red, green = chart.iloc[i - 2], chart.iloc[i - 1]
    assert (red.c < red.o).all() and (green.c > green.o).all()
    np.testing.assert_array_equal(green.h, trades.fill)
    np.testing.assert_array_equal(green.l, trades.sl)
    print(f"Checked {len(trades):,} filtered signal pairs, fills and stops", flush=True)


def metrics(label, arm, trades, minutes, quotes):
    start = minutes.searchsorted(study.minutes(trades.entry_time)[0])
    end = minutes.searchsorted(study.minutes(trades.exit_time)[-1], side="right")
    gross, sides = mark_leg(trades, minutes[start:end], quotes[4 * start:4 * end])
    equity = gross - FEE * sides
    dd = drawdown(equity)[0] / 100
    net = trades.net
    assert round(net.sum() * 100) == equity[-1]
    return dict(period=label, strategy=arm, trades=len(net), net=net.sum(), equity_dd=dd,
                net_dd_ratio=net.sum() / dd, win_pct=100 * net.gt(0).mean(),
                pf=net[net > 0].sum() / -net[net < 0].sum(), per_trade=net.mean())


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    cutoffs = engine.load_cutoffs()
    control = replay(bars, cutoffs)
    check_control(control)
    filtered = replay(bars, cutoffs, rejected_greens(bars))
    check_signals(bars, filtered)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    periods = dict(study.PERIODS)
    periods["2016-Dec 2026"] = (periods[study.MAIN[0]][0], periods[study.MAIN[1]][1])
    periods.update({str(y): (f"{y}-01-01", f"{y+1}-01-01") for y in range(2016, 2027)})
    rows = []
    for label, (start, end) in periods.items():
        for arm, trades in zip(ARMS, (control, filtered)):
            t = trades.loc[trades.session.ge(start) & trades.session.lt(end)]
            rows.append(metrics(label, arm, t, minutes, quotes))
    summary = pd.DataFrame(rows)
    print(summary.round(4).to_string(index=False))
    RUN.mkdir(parents=True, exist_ok=True)
    summary.round(6).to_csv(RUN / "summary.csv", index=False)
    for name, trades in (("control", control), ("after_red", filtered)):
        trades.to_csv(RUN / f"{name}.csv", index=False, float_format="%.2f")


if __name__ == "__main__":
    main()
