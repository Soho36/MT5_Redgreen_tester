"""Audit the four midpoint-entry runs, including the first eligible M30 close."""
import json

import numpy as np
import pandas as pd

import analyze_rtl_vwap_cross as cx
from analyze_gg_midpoint_retest import MinuteHistory, digest, e, gg
from prepare_midpoint_close_targets import ARMS, BASE, RUN
from verify_gg_vwap_ea import PERIODS, metrics


def exit_reasons(history, trades):
    bars, first = history.bars, history.first
    day, minute = bars["date"][first], bars["minute"][first] // 30 * 30
    cutoffs = e.load_cutoffs()
    flatten = (day != np.roll(day, 1)) | (minute >= [cutoffs.get(d, e.CUTOFF) for d in day])
    bar_close = bars["c"][first - 1]
    open_minute = history.time[first]
    open_price = bars["o"][first]
    entry = trades.entry_time.to_numpy("datetime64[m]").astype("int64")
    exit_minute = trades.exit_time.to_numpy("datetime64[m]").astype("int64")
    begin = np.searchsorted(open_minute, entry, side="right") - 1
    end = np.searchsorted(open_minute, exit_minute, side="right") - 1
    reasons = []
    for k, row in enumerate(trades.itertuples()):
        # A session cutoff can flatten a pending order filled on its opening
        # quote. Targets always require a close from a bar containing the fill or later.
        start = begin[k]
        filled_on_cutoff = (flatten[start] and entry[k] == open_minute[start]
                            and row.submitted.floor("30min") < row.entry_time.floor("30min")
                            and open_price[start] + .25 <= row.entry)
        if not filled_on_cutoff:
            start += 1
        decisions = slice(start, end[k] + 1)
        hit = np.flatnonzero(flatten[decisions] | (bar_close[decisions] >= row.threshold))
        stopped = row.exit_comment.startswith("sl")
        if len(hit):
            decision = start + hit[0]
            assert decision == end[k] and open_minute[decision] == exit_minute[k], row
            if stopped:
                # The native stop executes before the EA processes the opening quote.
                assert open_price[decision] <= row.low, row
            else:
                assert row.exit_price == open_price[decision], row
            reason = "flatten" if flatten[decision] else "close_target"
        else:
            assert stopped or row.exit_comment == "end of test", row
            reason = "end_of_test"
        if stopped:
            assert row.exit_price == row.low, row
            reason = "stop"
        reasons.append(reason)
    return reasons


def verify(history, strategy, target, tag):
    completion = json.loads((RUN / (tag + ".completed.json")).read_text())
    for name, checksum in completion["outputs"].items():
        assert digest(RUN / name) == checksum
    stats = pd.read_csv(RUN / (tag + "_stats.csv"), sep="\t", encoding="utf-16").iloc[0]
    orders = pd.read_csv(RUN / (tag + "_orders.csv"), sep="\t", encoding="utf-16")
    deals = cx.parse_report(RUN / (tag + ".htm"), gg.SPEC["symbol"], "buy limit")
    assert stats.failures == 0 and len(deals) == stats.trades and len(orders) == stats.placed
    assert deals.trade_profit.sum() == stats.gross and not deals.exit_comment.str.startswith("tp").any()
    np.testing.assert_array_equal(deals.trade_profit, (deals.exit_price - deals.fill_price) * 2)
    history.check_orders(orders, deals, green=strategy == "gg", target_from_high=target == "high")
    trades = deals.merge(orders, on="ticket", how="left", validate="one_to_one")
    assert trades.entry_time.gt(trades.submitted).all()
    np.testing.assert_array_equal(trades.submitted, pd.to_datetime(trades.activated, unit="s"))
    np.testing.assert_array_equal(trades.fill_price, trades.entry)
    np.testing.assert_array_equal(trades.original_sl, trades.low)
    trades["reason"] = exit_reasons(history, trades)
    return cx.economics(trades, gg.SPEC)


def main():
    history = MinuteHistory()
    calendar = gg.nq_calendar()
    rows, common = [], []
    for strategy in ("gg", "rtl"):
        baseline = BASE / f"ymbase_20261023_{strategy}_nq.htm"
        frozen = gg.FROZEN if strategy == "gg" else cx.FROZEN
        assert digest(baseline) == frozen[baseline]
        base = cx.economics(cx.parse_report(baseline, gg.SPEC["symbol"]), gg.SPEC)
        runs = {"breakout": base}
        for target in ("midpoint", "high"):
            trades = verify(history, strategy, target, ARMS[strategy, target])
            trades.to_csv(RUN / f"trades_{strategy}_{target}.csv", index=False)
            runs[target] = trades
        keys = ["signal_bar", "submitted", "entry_time", "fill_price", "original_sl"]
        matched = runs["midpoint"].merge(runs["high"], on=keys, validate="one_to_one",
                                         suffixes=("_mid", "_high"))
        for period, (start, end) in PERIODS.items():
            cal = calendar[(calendar >= start) & (calendar < end)]
            paired = matched[matched.submitted.ge(start) & matched.submitted.lt(end)]
            common.append(dict(strategy=strategy, period=period, identical_entries=len(paired),
                               midpoint_net=paired.net_dollars_mid.sum(), high_net=paired.net_dollars_high.sum()))
            for name, data in runs.items():
                part = data[data.session.ge(start) & data.session.lt(end)]
                row = dict(strategy=strategy, target=name, period=period, **metrics(part, cal),
                           win_pct=100 * part.net_dollars.gt(0).mean())
                if name != "breakout":
                    for reason in ("close_target", "stop", "flatten", "end_of_test"):
                        row[reason + "_pct"] = 100 * part.reason.eq(reason).mean()
                rows.append(row)
    result = pd.DataFrame(rows)
    result.to_csv(RUN / "comparison.csv", index=False)
    paired_result = pd.DataFrame(common)
    paired_result.to_csv(RUN / "matched_entries.csv", index=False)
    print(result.round(3).to_string(index=False))
    print(paired_result.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
