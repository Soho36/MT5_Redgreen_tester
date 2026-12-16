"""Restrict RTL's first-green order change to a six-bar decline ending on the red."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_gg_after_red import metrics
from analyze_rtl_first_green import annotate, OUT as PRIOR
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import EARLY, RTL, check_control, load_control, replay

OUT = study.ROOT / "Reports/rtl_first_green_decline"
THRESHOLDS = (2, 3, 4)


def decline(chart, switch):
    """Score each completed candle, using the prior 20 bars to scale the six-bar drop."""
    gap = (chart.o - chart.c.shift()).where(switch, 0).fillna(0).cumsum()
    close = chart.c - gap
    high, low = chart.h - gap, chart.l - gap
    tr = np.maximum(high, close.shift()) - np.minimum(low, close.shift())
    typical = tr.rolling(20).mean().shift(6)
    return (close.shift(6) - close) / typical.where(typical > 0)


def paired_months(base, variant, start, end):
    """Paired dollar change, resampling whole months jointly for the two runs."""
    months = pd.period_range(start, pd.Timestamp(end) - pd.Timedelta(days=1), freq="M")
    def monthly(t):
        return t.groupby(t.session.dt.to_period("M")).net.sum().reindex(months, fill_value=0)
    delta = (monthly(variant) - monthly(base)).to_numpy()
    np.testing.assert_allclose(delta.sum(), variant.net.sum() - base.net.sum(), atol=1e-6)
    draws = np.random.default_rng(42).choice(delta, size=(20000, len(delta))).sum(axis=1)
    return np.quantile(draws, [0.025, 0.975])


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    chart = pd.DataFrame({k: bars[k] for k in "ohlc"}).groupby(minutes // 30).agg(
        {"o": "first", "h": "max", "l": "min", "c": "last"})
    switches = engine.roll_switches(bars["date"][-1], study.SOURCE.with_name(engine.ROLLS.name))
    dates = bars["date"][np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])]
    switch = np.isin(dates, switches) & np.r_[True, np.diff(dates) != 0]
    assert switch.sum() == len(switches)
    score = decline(chart, switch)
    cutoffs = engine.load_cutoffs()
    periods = {name: study.PERIODS[name] for name in study.MAIN}
    periods["2016-Dec 2026"] = ("2016-01-01", "2026-12-05")
    periods.update({str(y): (f"{y}-01-01", f"{y+1}-01-01") for y in range(2016, 2027)})
    OUT.mkdir(exist_ok=True, parents=True)
    rows = []
    for rule, rr in ((EARLY, 0.1), (RTL, 1.0)):
        for mode in ("original", "any", *THRESHOLDS, "cancel_3"):
            cancel = mode == "cancel_3"
            threshold = 3 if cancel else mode
            slots = set(score.index[score.ge(threshold)]) if threshold in THRESHOLDS else None
            t = replay(bars, quotes, rule, cutoffs, lower_on_green=mode != "original",
                       lower_red_slots=slots, cancel_only=cancel)
            annotate(t, chart, minutes, quotes)
            if mode == "original":
                check_control(t, load_control(rr))
                baseline = t
            elif mode == "any":
                saved = pd.read_csv(PRIOR / f"rtl_{rr}_green.csv",
                                    parse_dates=["submitted", "entry_time", "exit_time", "session"])
                check_control(t, saved)
            else:
                j = chart.index.get_indexer(study.minutes(t.submitted) // 30)
                t["red_drop"] = score.to_numpy()[j - 2].copy()
                t.loc[~t.green, "red_drop"] = np.nan
                assert t.loc[t.green, "red_drop"].ge(threshold).all()
                if cancel:
                    assert not t.green.any()
                elif mode == 3:
                    primary = t
                t.to_csv(OUT / f"rtl_{rr}_drop_{mode}.csv", index=False, float_format="%.6f")
            for label, (start, end) in periods.items():
                sample = t.loc[t.session.ge(start) & t.session.lt(end)]
                base = baseline.loc[baseline.session.ge(start) & baseline.session.lt(end)]
                row = metrics(label, rule, sample, minutes, quotes)
                green = sample.loc[sample.green]
                below = green.loc[green.below_red_through_exit]
                extra = len(sample) - len(base)
                delta = sample.net.sum() - base.net.sum()
                row.update(drop=mode, green_fills=len(green), green_net=green.net.sum(),
                           below_red=len(below), below_red_wins=below.net.gt(0).sum(),
                           extra_trades=extra, net_change=delta, change_extra_tick=delta - extra * 0.50)
                if label in study.MAIN and mode in THRESHOLDS:
                    row["low"], row["high"] = paired_months(base, sample, start, end)
                if cancel:
                    with_green = primary.loc[primary.session.ge(start) & primary.session.lt(end)]
                    row["green_vs_cancel"] = with_green.net.sum() - sample.net.sum()
                    if label in study.MAIN:
                        row["green_low"], row["green_high"] = paired_months(sample, with_green, start, end)
                rows.append(row)
            print(rule, mode, "complete", flush=True)
    summary = pd.DataFrame(rows)
    summary.round(6).to_csv(OUT / "summary.csv", index=False)
    cols = ["period", "strategy", "drop", "trades", "net", "equity_dd", "net_dd_ratio", "green_fills",
            "green_net", "net_change", "low", "high"]
    print(summary.loc[summary.period.isin(study.MAIN), cols].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
