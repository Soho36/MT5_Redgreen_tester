"""Replay M15 entry alternatives while retaining the qualifying M30 as fallback."""
import numpy as np
import pandas as pd

import compare_m30_m15_split as original

OUT = original.OUT / "fallback"
POLICIES = ("final_matching", "either_matching", "final_any_color")


def order_levels(parent, child, color, policy):
    direction = 1 if color == "green" else -1
    large = parent[(parent.high - parent.low > original.LIMIT) &
                   ((parent.close - parent.open) * direction > 0)]
    # The engine attempts submission at the first quote of the next observed M30.
    opening_quote = parent.open.shift(-1).reindex(large.index)
    selected = pd.DataFrame(columns=["high", "low", "half"], dtype=float)
    for half in ([1, 0] if policy == "either_matching" else [1]):
        bar = child.reindex(large.index * 2 + half).set_axis(large.index)
        span = bar.high - bar.low
        matches = (bar.close - bar.open) * direction > 0
        usable = (bar.minutes.eq(15) & span.gt(0) & span.le(original.LIMIT) &
                  bar.high.gt(opening_quote) & ~bar.index.isin(selected.index))
        if policy != "final_any_color":
            usable &= matches
        selected = pd.concat([selected, bar.loc[usable, ["high", "low"]].assign(half=half + 1)])
    return selected


def parent_slots(trades, parent):
    slot = trades.submitted.to_numpy(dtype="datetime64[s]").astype("int64") // 1800
    i = parent.index.get_indexer(slot)
    assert (i > 0).all()
    return parent.index[i - 1]


def main():
    bars = original.engine.load_minutes(source=original.SOURCE)
    parent, child = original.candles(bars, 30), original.candles(bars, 15)
    cutoffs = original.engine.load_cutoffs()
    OUT.mkdir(exist_ok=True, parents=True)
    result = []
    composition = []
    for strategy, color in [("rtl", "red"), ("gg", "green")]:
        base = pd.read_csv(original.OUT / f"{strategy}_baseline_trades.csv", parse_dates=["submitted"])
        base_slots = parent_slots(base, parent)
        first = child.reindex(base_slots * 2)
        last = child.reindex(base_slots * 2 + 1)
        sign = 1 if color == "green" else -1
        mixed = ((first.close - first.open).to_numpy() * sign > 0) & ((last.close - last.open).to_numpy() * sign < 0)
        for period, (start, end) in original.PERIODS.items():
            sample = base[base.submitted.between(start, end, inclusive="left") & base.parent_range.gt(original.LIMIT)]
            matched = sample[mixed[sample.index]]
            composition.append(dict(strategy=strategy, period=period, large=len(sample),
                                    first_matching_last_opposite=len(matched), baseline_net=matched.net.sum()))
        for policy in POLICIES:
            levels = order_levels(parent, child, color, policy)
            trades, _ = original.engine.simulate_m30_ea(
                bars, signal=color, cutoffs=cutoffs, signal_entries=levels.high.to_dict(),
                signal_stops=levels.low.to_dict())
            source = parent_slots(trades, parent)
            half = levels.half.reindex(source).fillna(0).to_numpy(dtype=int)
            # Read back both levels from the specified source candle for every filled order.
            for value, field in [("requested", "high"), ("sl", "low")]:
                expected = parent[field].reindex(source).to_numpy(copy=True)
                use = half > 0
                expected[use] = child[field].reindex(source[use] * 2 + half[use] - 1).to_numpy()
                np.testing.assert_array_equal(trades[value], expected)
            trades["half"] = half
            trades["used_m15"] = half > 0
            trades["parent_range"] = (parent.high - parent.low).reindex(source).to_numpy()
            assert trades.loc[trades.used_m15, "parent_range"].gt(original.LIMIT).all()
            assert (trades.loc[use, "fill"] - trades.loc[use, "sl"]).between(0, original.LIMIT, inclusive="right").all()
            assert (trades.entry_time >= trades.submitted).all()
            trades["net"] = (trades.exit_price - trades.fill) * original.engine.POINT_VALUE - original.COST
            trades.to_csv(OUT / f"{strategy}_{policy}_trades.csv", index=False)
            for period, (start, end) in original.PERIODS.items():
                sample = trades[trades.submitted.between(start, end, inclusive="left")]
                result.append(dict(strategy=strategy, policy=policy, period=period,
                                   first_half_fills=sample.half.eq(1).sum(), **original.metrics(sample)))
            print(strategy, policy, "completed", flush=True)
    reference = pd.read_csv(original.OUT / "comparison.csv").assign(first_half_fills=0)
    pd.concat([reference, pd.DataFrame(result)], ignore_index=True).to_csv(OUT / "comparison.csv", index=False)
    pd.DataFrame(composition).to_csv(OUT / "baseline_mixed_candles.csv", index=False)


if __name__ == "__main__":
    main()
