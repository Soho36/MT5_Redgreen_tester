"""Compare the M30 baseline with a final-M15 substitution above 100 NQ points."""
from pathlib import Path

import numpy as np
import pandas as pd

import rtl_weekly_engine as engine
from project_paths import PROJECT_ROOT

SOURCE = engine.MINUTES.parent / "NQ_extended_20261114" / engine.MINUTES.name
OUT = PROJECT_ROOT / "Reports/m30_m15_split_100_20261128"
NATIVE = PROJECT_ROOT / "Reports/rtl_gg_exclude16_20261101"
LIMIT = 100
COST = 1.05
PERIODS = {
    "Full history": ("2010-06-07", "2026-11-14"),
    "2010-15": ("2010-06-07", "2016-01-01"),
    "2016-19": ("2016-01-01", "2020-01-01"),
    "2020-Sep 2026": ("2020-01-01", "2026-10-01"),
    "Oct 2026": ("2026-10-01", "2026-11-01"),
    "Nov 2-13 2026": ("2026-11-02", "2026-11-14"),
}


def candles(bars, width):
    slots = bars["day"] * (1440 // width) + bars["minute"] // width
    start = np.flatnonzero(np.r_[True, slots[1:] != slots[:-1]])
    end = np.r_[start[1:], len(slots)]
    return pd.DataFrame({
        "open": bars["o"][start], "high": np.maximum.reduceat(bars["h"], start),
        "low": np.minimum.reduceat(bars["l"], start), "close": bars["c"][end - 1],
        "minutes": end - start,
    }, index=slots[start])


def substitution(parent, child, color):
    direction = 1 if color == "green" else -1
    oversized = parent[(parent.high - parent.low > LIMIT) &
                       ((parent.close - parent.open) * direction > 0)]
    final = child.reindex(oversized.index * 2 + 1)
    final.index = oversized.index
    eligible = final[(final.minutes == 15) & ((final.close - final.open) * direction > 0)
                     & (final.high - final.low <= LIMIT)]
    return eligible.high.to_dict(), eligible.low.to_dict(), set(oversized.index.difference(eligible.index))


def verify_levels(trades, parent, child, split, color):
    # Each submission uses the previous observed M30 slot, including at session boundaries.
    submission_slot = trades.submitted.to_numpy(dtype="datetime64[s]").astype("int64") // 1800
    previous = parent.index.get_indexer(submission_slot)
    assert (previous > 0).all()
    source = parent.iloc[previous - 1].copy()
    used_child = (source.high - source.low > LIMIT).to_numpy() if split else np.zeros(len(trades), bool)
    selected = child.loc[source.index[used_child] * 2 + 1]
    assert selected.minutes.eq(15).all()
    assert (selected.high - selected.low <= LIMIT).all()
    for prices in (source, selected):
        assert ((prices.close > prices.open) if color == "green" else (prices.close < prices.open)).all()
    for field, col in [("high", "requested"), ("low", "sl")]:
        expected = source[field].to_numpy(copy=True)
        expected[used_child] = selected[field].to_numpy()
        np.testing.assert_array_equal(trades[col], expected)
    trades["used_m15"] = used_child
    trades["parent_range"] = (source.high - source.low).to_numpy()
    trades["risk_points"] = trades.fill - trades.sl
    if split:
        assert trades.risk_points.between(0, LIMIT, inclusive="right").all()
    assert (trades.entry_time >= trades.submitted).all()
    assert (trades.exit_time >= trades.entry_time).all()


def verify_native(trades, strategy):
    ledger = pd.read_csv(NATIVE / f"ex16_20261101_{strategy}_base_all_trades.csv",
                         parse_dates=["submitted", "entry_time", "exit_time"])
    # Primary eras in the archived native run; the two datasets have different endpoints.
    def primary(t):
        return t[t.submitted.between("2016-01-01", "2026-10-01", inclusive="left")]
    actual, expected = primary(trades), primary(ledger)
    for col, native_col in [("requested", "requested_price"), ("sl", "original_sl"),
                            ("fill", "fill_price"), ("exit_price", "exit_price")]:
        np.testing.assert_array_equal(actual[col], expected[native_col])
    for col in ["submitted", "entry_time", "exit_time"]:
        np.testing.assert_array_equal(actual[col].dt.floor("min"), expected[col].dt.floor("min"))
    return len(actual)


def metrics(t):
    net = t.net.to_numpy()
    balance = np.r_[0, net.cumsum()]
    return dict(trades=len(t), m15_fills=int(t.used_m15.sum()), net=net.sum(),
                win_pct=100 * (net > 0).mean(), pf=net[net > 0].sum() / -net[net < 0].sum(),
                closed_dd=(np.maximum.accumulate(balance) - balance).max(),
                stop_exits=int(t.reason.eq("sl").sum()), worst_trade=net.min())


def main():
    bars = engine.load_minutes(source=SOURCE)
    assert bars["date"][-1] == 20261113
    parent, child = candles(bars, 30), candles(bars, 15)
    cutoffs = engine.load_cutoffs()
    OUT.mkdir(exist_ok=True, parents=True)
    results = []
    for strategy, color in [("rtl", "red"), ("gg", "green")]:
        entries, stops, skips = substitution(parent, child, color)
        for policy in ["baseline", "split"]:
            split = policy == "split"
            options = dict(signal_entries=entries, signal_stops=stops, signal_skips=skips) if split else {}
            trades, _ = engine.simulate_m30_ea(bars, signal=color, cutoffs=cutoffs, **options)
            verify_levels(trades, parent, child, split, color)
            if not split:
                print(strategy, "native reference trades matched:", verify_native(trades, strategy), flush=True)
            trades["net"] = (trades.exit_price - trades.fill) * engine.POINT_VALUE - COST
            trades.to_csv(OUT / f"{strategy}_{policy}_trades.csv", index=False)
            for period, (start, end) in PERIODS.items():
                sample = trades[trades.submitted.between(start, end, inclusive="left")]
                results.append(dict(strategy=strategy, policy=policy, period=period, **metrics(sample)))
            print(strategy, policy, "finished", flush=True)
    result = pd.DataFrame(results)
    result.to_csv(OUT / "comparison.csv", index=False, float_format="%.6f")
    print(result.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
