"""Replay two independent red breakouts with a shared gross stop-risk budget."""
import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from analyze_rtl_gg_merges import check_control
from analyze_rtl_gg_portfolios import FEE, drawdown, mark_all, portfolio
from analyze_rtl_split_exit import load_control
from project_paths import PROJECT_ROOT
from verify_rtl_gg_independent import check_report, ledger

RUN = PROJECT_ROOT / "Reports/rtl_independent_mae_20261217"
PREFIX = "rtl_independent_mae_20261217_"
TARGETS = {"RTL": 0.1, "RTL2": 1.0}
SINGLES = {
    "RTL": "rtl_optional_runner_20261210/rtl_optional_runner_20261210_off_deals.tsv",
    "RTL2": "rtl_single_controls_20261212/rtl_single_20261212_1r_deals.tsv",
}


def replay(bars, quotes, limit, *, linked=False):
    minutes = bars["day"] * 1440 + bars["minute"]
    first = np.flatnonzero(np.r_[True, np.diff(minutes // 30) != 0])
    dates = bars["date"][first]
    high = np.maximum.reduceat(bars["h"], first)
    low = np.minimum.reduceat(bars["l"], first)
    cutoffs = engine.load_cutoffs()
    working, held, closed, blocked = {}, {}, [], []

    def stamp(q):
        i, tick = divmod(q, 4)
        return engine.stamp(bars["day"][i], bars["minute"][i], tick)

    def close(name, q, price, reason):
        position = held.pop(name)
        closed.append(dict(**position, exit_time=stamp(q), exit_price=price, reason=reason,
                           gross=(price - position["fill"]) * study.POINT))

    for j in range(max(1, dates.searchsorted(20160101)), len(first)):
        q = 4 * first[j]
        # Resting orders can execute on the opening quote before this M30 decision.
        for name in TARGETS:
            start = 4 * first[j - 1] + 1
            if name in working:
                hits = np.flatnonzero(quotes[start:q + 1] >= working[name]["fill"])
                if hits.size:
                    buy = start + hits[0]
                    held[name] = dict(**working.pop(name), entry_time=stamp(buy))
                    start = buy + 1
            if name in held:
                stop = held[name]["sl"]
                hits = np.flatnonzero(quotes[start:q + 1] <= stop)
                if hits.size:
                    close(name, start + hits[0], stop, "sl")

        minute = minutes[first[j]] % 1440
        rollover = dates[j] != dates[j - 1]
        cutoff = minute >= cutoffs.get(dates[j], engine.CUTOFF)
        if rollover or cutoff:
            working.clear()
            for name in list(held):
                close(name, q, quotes[q], "fallback" if rollover else "flatten")
            if cutoff:
                continue
        available = [name for name in TARGETS if name not in held]
        if linked and held:
            available.clear()  # Original split waits until the whole entry has exited.
        previous_close = quotes[q - 1]
        for name in list(held):
            if previous_close >= held[name]["target"]:
                close(name, q, quotes[q], "target")

        entry, stop = high[j - 1], low[j - 1]
        if minute < 60 or not 0 < entry - stop <= 200:
            working.clear()
            continue
        if previous_close >= bars["o"][first[j - 1]]:
            continue
        working.clear()
        if entry <= quotes[q]:
            continue
        risk = (entry - stop) * study.POINT
        reserved = sum((p["fill"] - p["sl"]) * study.POINT for p in held.values())
        for name in available:
            if limit and reserved + risk > limit:
                blocked.append(dict(submitted=stamp(q), strategy=name, existing=reserved,
                                    proposed=risk, reentry=bool(held)))
                continue
            working[name] = dict(strategy=name, submitted=stamp(q), fill=entry, sl=stop,
                                 target=entry + TARGETS[name] * (entry - stop))
            reserved += risk
    assert not held and not working
    trades = pd.DataFrame(closed)
    trades["session"] = trades.submitted.dt.normalize()
    return {name: trades[trades.strategy.eq(name)] for name in TARGETS}, pd.DataFrame(blocked)


def verify_native(limit, runs, dd):
    prefix = PREFIX + str(limit)
    native = pd.read_csv(RUN / (prefix + "_trades.tsv"), sep="\t")
    assert native.lots.eq(1).all() and set(native.strategy) == set(TARGETS)
    for name, reference in runs.items():
        actual = native[native.strategy.eq(name)]
        if not limit:
            single = pd.read_csv(RUN.parent / SINGLES[name], sep="\t")
            assert single.volume.eq(1).all()
            for side, time, price in [(0, "entry_time", "fill"), (1, "exit_time", "exit_price")]:
                deals = single[single.side.eq(side)]
                np.testing.assert_array_equal(deals.time, actual[time])
                np.testing.assert_array_equal(deals.price, actual[price])
        for col in ("submitted", "entry_time", "exit_time"):
            times = pd.to_datetime(actual[col], unit="s")
            np.testing.assert_array_equal(times.dt.floor("min"), reference[col].dt.floor("min"))
        for col in ("fill", "sl", "exit_price", "reason", "gross"):
            np.testing.assert_array_equal(actual[col], reference[col])
        np.testing.assert_allclose(actual.target, reference.target, rtol=0, atol=1e-8)
        np.testing.assert_allclose(actual.net, reference.gross - 2 * FEE / 100, rtol=0, atol=1e-8)
    check_report(prefix, native, dd, path=RUN / (prefix + ".htm"))


def verify_linked(runs, mode):
    folder = RUN.parent / "rtl_split_mae_20261217"
    if mode == 3:
        folder /= "25k"
    deals = pd.read_csv(folder / f"rtl_split_mae_20261217_{mode}_deals.tsv", sep="\t")
    trades = pd.concat(runs.values())
    for side, time, price in [(0, "entry_time", "fill"), (1, "exit_time", "exit_price")]:
        one = deals[deals.side.eq(side)]
        one = one.loc[one.index.repeat(one.volume.astype(int))]
        expected = pd.DataFrame({"minute": pd.to_datetime(one.time, unit="s").dt.floor("min"),
                                 "price": one.price})
        actual = pd.DataFrame({"minute": trades[time].dt.floor("min"), "price": trades[price]})
        keys = ["minute", "price"]
        pd.testing.assert_frame_equal(actual.sort_values(keys, ignore_index=True),
                                      expected.sort_values(keys, ignore_index=True), check_dtype=False)


def compare_entries(reference, runs, blocked):
    for name, trades in runs.items():
        base = reference[name].set_index("submitted")
        actual = trades.set_index("submitted")
        assert base.index.is_unique and actual.index.is_unique
        common = base.index.intersection(actual.index)
        pd.testing.assert_frame_equal(base.loc[common], actual.loc[common])
        rejected = blocked[blocked.strategy.eq(name) & blocked.reentry]
        print(name, "blocked while other open, filled in control", len(base.index.intersection(rejected.submitted)))
        for label, frame in [("only separate", base.drop(common)), ("only shared", actual.drop(common))]:
            print(name, label, len(frame), round(frame.gross.sum() - len(frame) * 2 * FEE / 100, 2))


def summarize(runs, minutes, quotes):
    fast, slow = runs.values()
    _, legs = mark_all(runs, minutes, quotes)
    net, dd, _, _ = portfolio(*legs.values(), ticks=0)
    cash = pd.concat([pd.Series(-FEE, index=t.entry_time) for t in runs.values()] +
                     [pd.Series(np.rint(t.gross.values * 100) - FEE, index=t.exit_time) for t in runs.values()])
    balance = np.r_[0, cash.groupby(level=0).sum().cumsum()]
    assert balance[-1] == net
    risk = []
    for t in runs.values():
        amount = (t["fill"] - t.sl).to_numpy() * study.POINT
        risk.extend([pd.Series(amount, index=t.entry_time), pd.Series(-amount, index=t.exit_time)])
    exposure = pd.concat(risk).groupby(level=0).sum().cumsum()
    assert exposure.min() >= 0 and exposure.iloc[-1] == 0
    idx = slow.entry_time.searchsorted(fast.entry_time, side="left") - 1
    overlaps = (idx >= 0) & (slow.exit_time.to_numpy()[idx] > fast.entry_time.to_numpy())
    return dict(fast=len(fast), runner=len(slow), reentries=int(overlaps.sum()), net=net / 100,
                equity_dd=dd / 100, balance_dd=drawdown(balance)[0] / 100, ratio=net / dd,
                max_risk=exposure.max())


def main():
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    quotes = replay_quotes(bars)
    rows = []
    yearly = {}
    for limit, linked in [(0, False), (450, False), (750, False), (450, True), (750, True)]:
        runs, rejected = replay(bars, quotes, limit, linked=linked)
        if not limit:
            for name, rr in TARGETS.items():
                check_control(runs[name], load_control(rr))
        elif not linked:
            recent = rejected[rejected.submitted.ge("2020-01-01")]
            print(limit, "blocked submissions by leg and whether the other was open")
            print(recent.groupby(["strategy", "reentry"]).size())
            recent.to_csv(RUN / f"blocked_{limit}.csv", index=False)
        for period in study.MAIN:
            if linked and period != study.MAIN[-1]:
                continue
            sample = {name: study.period(t, period) for name, t in runs.items()}
            stats = summarize(sample, minutes, quotes)
            assert not limit or stats["max_risk"] <= limit
            rows.append(dict(limit=limit, linked=linked, period=period, **stats))
            if period == study.MAIN[-1]:
                trades = pd.concat(sample.values())
                label = ("linked" if linked else "independent") + f"_{limit}"
                yearly[label] = (trades.gross - 2 * FEE / 100).groupby(trades.session.dt.year).sum()
                assert round(yearly[label].sum(), 2) == stats["net"]
            if linked:
                verify_linked(sample, 3 if limit == 450 else 2)
            elif period == study.MAIN[-1]:
                verify_native(limit, sample, stats["equity_dd"])
                if limit:
                    compare_entries(control, sample, recent)
                else:
                    control = sample
    original = pd.read_csv(RUN / (PREFIX + "gg_trades.tsv"), sep="\t")
    pd.testing.assert_frame_equal(original, ledger("recent"), check_exact=True)
    result = pd.DataFrame(rows)
    pd.DataFrame(yearly).to_csv(RUN / "yearly.csv", index_label="year", float_format="%.2f")
    result.to_csv(RUN / "comparison.csv", index=False, float_format="%.4f")
    print(result.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
