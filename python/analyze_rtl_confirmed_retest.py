"""Audit the native RTL retest against M1 prices and compare with the native baseline."""
import json

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_regression_slope import PERIODS, SYMBOL, metrics
from analyze_rtl_vwap_cross import parse_report
from audit_granularity_ledgers import reconcile_totals
from prepare_rtl_confirmed_retest import BASE, CONTROL, RUN, TAG
from prepare_rtl_cost_floor import sha
from rtl_sell_limit_fade import CACHE


def replay(bars, tick_counts, cutoffs, extra_tick=0):
    """Visit M30 decisions and only minutes that can fill a resting order or hit the stop."""
    o, h, l, c = (bars[k] for k in "ohlc")
    day, minute, date = (bars[k] for k in ("day", "minute", "date"))
    slot = day * 48 + minute // 30
    first = np.flatnonzero(np.r_[True, slot[1:] != slot[:-1]])
    end = np.r_[first[1:], len(o)]
    high, low = np.maximum.reduceat(h, first), np.minimum.reduceat(l, first)
    low_first = e.low_first(o, c)
    signal = broken = order = position = None
    placed, trades = [], []
    skipped = 0

    def exit_trade(i, k, price, reason):
        nonlocal position
        trades.append(dict(**position, exit_time=e.stamp(day[i], minute[i], k),
                           exit_price=price, reason=reason))
        position = None

    def handle_quote(i, k, bid):
        nonlocal order, position
        if position is not None and bid <= position["original_sl"]:
            exit_trade(i, k, position["original_sl"], "sl")
        if order is not None and bid + .25 <= order["requested_price"] - extra_tick:
            position = dict(**order, entry_time=e.stamp(day[i], minute[i], k),
                            fill_price=order["requested_price"])
            order = None

    # The native tester warms up June 7-9 and begins trading on June 10.
    for b in range(max(1, np.searchsorted(date[first], 20100610)), len(first)):
        i, j = first[b], b-1
        handle_quote(i, 0, o[i])
        cutoff = cutoffs.get(date[i], e.CUTOFF)
        after_close = minute[i] // 30 * 30 >= cutoff
        if date[i] != date[first[j]] or after_close:
            signal = broken = order = None
            if position is not None:
                exit_trade(i, 0, o[i], "flatten")
        if after_close:
            continue

        prev_close = c[i-1]
        if position is not None:
            target = 2 * position["fill_price"] - position["original_sl"]
            if prev_close >= target:
                exit_trade(i, 0, o[i], "target")
        elif minute[i] < 60:
            signal = broken = order = None
        else:
            consumed = False
            if broken is not None:
                contiguous = slot[i] == slot[first[broken]] + 2 and slot[first[j]] == slot[i]-1
                if contiguous and prev_close > high[signal]:
                    consumed = True
                    if o[i] + .25 > high[signal]:
                        order = dict(submitted=e.stamp(day[i], minute[i], 0),
                                     requested_price=high[signal], original_sl=low[signal],
                                     signal_slot=slot[first[signal]], break_slot=slot[first[broken]])
                        placed.append(order)
                    else:
                        skipped += 1
                signal = broken = None
            elif signal is not None and high[j] > high[signal]:
                if slot[i] == slot[first[j]] + 1:
                    broken = j
                    consumed = True
                else:
                    signal = None
            if not consumed and prev_close < o[first[j]]:
                signal, order = j, None

        if position is None and order is None:
            continue
        # An entry's bid trigger is always above or equal to its stop for the normal
        # model; scan both levels to cover gaps and the stricter fill sensitivity.
        stop = (order or position)["original_sl"]
        trigger = stop if order is None else max(stop, order["requested_price"]-.25-extra_tick)
        for m in i + np.flatnonzero(l[i:end[b]] <= trigger):
            quotes = (o[m],) if tick_counts[m] == 1 else e.path(o[m], h[m], l[m], c[m], low_first[m])
            for k, p in enumerate(quotes):
                if m != i or k:
                    handle_quote(m, k, p)
            if order is None and position is None:
                break
    if position is not None:
        exit_trade(len(o)-1, 3, c[-1], "end")
    return pd.DataFrame(trades), pd.DataFrame(placed), skipped


def main():
    baseline = parse_report(BASE / (CONTROL + ".htm"), SYMBOL)
    reconcile_totals(baseline, BASE / f"runband_{CONTROL}_1.00_stats.csv", CONTROL)
    native = parse_report(RUN / (TAG + ".htm"), SYMBOL, entry_type="buy limit")
    stats_file = RUN / (TAG + "_stats.csv")
    assert sha(stats_file) == json.loads((RUN / (TAG + ".completed.json")).read_text())["outputs"][stats_file.name]
    stats = pd.read_csv(stats_file, sep="\t", encoding="utf-16").iloc[0]
    assert stats.failures == 0 and len(native) == stats.trades and native.trade_profit.sum() == stats.gross
    bars = e.load_minutes(CACHE)
    ticks = pd.read_csv(e.MINUTES, sep="\t", usecols=[6]).iloc[:, 0].to_numpy()
    assert len(ticks) == len(bars["o"]) and (ticks >= 1).all()
    assert (bars["h"][ticks == 1] == bars["l"][ticks == 1]).all()
    cutoffs = e.load_cutoffs()
    verified, orders, skips = replay(bars, ticks, cutoffs)
    assert len(orders) == stats.placed and skips == stats.skipped_open
    assert len(native) == len(verified)
    for column in ("submitted", "entry_time", "exit_time"):
        np.testing.assert_array_equal(native[column].to_numpy("datetime64[m]"),
                                      verified[column].to_numpy("datetime64[m]"))
    for column in ("requested_price", "fill_price", "original_sl", "exit_price"):
        np.testing.assert_array_equal(native[column], verified[column])
    np.testing.assert_array_equal(native.exit_comment.str.startswith("sl"), verified.reason.eq("sl"))
    verified.to_csv(RUN / "verified_retest_trades.csv", index=False)
    tighter, _, _ = replay(bars, ticks, cutoffs, extra_tick=.25)
    tighter["trade_profit"] = 2 * (tighter.exit_price - tighter.fill_price)
    rows = []
    for name, frame in (("baseline", baseline), ("retest", native), ("one_tick_through", tighter)):
        np.testing.assert_array_equal(frame.trade_profit, 2 * (frame.exit_price-frame.fill_price))
        frame["net_cents"] = (100 * frame.trade_profit).round().astype(int) - 105
        for period, (start, end) in PERIODS.items():
            part = frame[frame.submitted.ge(start) & frame.submitted.lt(end)]
            row = dict(period=period, entry=name, **metrics(part), win_pct=100*part.net_cents.gt(0).mean())
            if name == "retest":
                row["limits_placed"] = int((orders.submitted.ge(start) & orders.submitted.lt(end)).sum())
            rows.append(row)
    results = pd.DataFrame(rows)
    results.to_csv(RUN / "comparison.csv", index=False)
    print(results.round(3).to_string(index=False))
    print(f"Verified {len(native)} trades, {len(orders)} submissions, {skips} already-marketable skips.")


if __name__ == "__main__":
    main()
