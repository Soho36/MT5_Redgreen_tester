"""Replay a single short at the stop of an M30 RTL long, with a close-confirmed 1R target."""
from __future__ import annotations

import numpy as np
import pandas as pd

import analyze_rtl_vwap_cross as reference
import rtl_weekly_engine as rtl
from analyze_rtl_vwap import max_dd
from compare_pullback_targets import check_native
from project_paths import PROJECT_ROOT
from rtl_sell_limit_fade import COST, PERIODS, POINT_VALUE, TICK
from verify_rtl_failed_breakout_short import digest, load_quote_index

RUN = PROJECT_ROOT / "Reports/rtl_stop_reversal_20261209"
MODES = ("baseline", "exact_close", "next_ask")


def simulate(index, cutoffs, mode, first_submission=None):
    if mode not in MODES:
        raise ValueError(mode)
    bars = index.b
    day, minute, date = (bars[key] for key in ("day", "minute", "date"))
    o, h, l, c = (bars[key] for key in "ohlc")
    pending = pos = None
    trades = []
    prev_date = last_flat = None
    cover_next = False

    def close(time, price, reason):
        nonlocal pos, cover_next
        trades.append({**pos, "exit_time": time, "exit_price": price, "reason": reason})
        pos = None
        cover_next = False

    for j, (start, end) in enumerate(zip(index.starts, index.ends)):
        for i in range(start, end):
            if i != start:
                # A trigger can switch sides in the same minute. Once a level can
                # trade, visit the entire ordered path, including the remaining quotes.
                active = (pending is not None and h[i] >= pending["requested"]) or (
                    pos is not None and (l[i] <= pos["sl"] if pos["side"] == "long" else h[i] >= pos["sl"]))
                if not active:
                    continue
            for k, bid in enumerate(rtl.path(o[i], h[i], l[i], c[i], index.lowfirst[i])):
                if pos is not None:
                    if pos["side"] == "short" and bid >= pos["sl"]:
                        close(rtl.stamp(day[i], minute[i], k), pos["sl"], "sl")
                    elif pos["side"] == "long" and bid <= pos["sl"]:
                        time = rtl.stamp(day[i], minute[i], k)
                        parent = pos
                        close(time, parent["sl"], "sl")
                        if mode != "baseline":
                            pos = dict(side="short", submitted=time, entry_time=time,
                                       requested=parent["sl"], fill=parent["sl"], sl=parent["fill"],
                                       target=2 * parent["sl"] - parent["fill"])
                if pending is not None and bid >= pending["requested"]:
                    pos = dict(**pending, side="long", fill=pending["requested"],
                               entry_time=rtl.stamp(day[i], minute[i], k))
                    pending = None
                if i != start or k != 0:
                    continue

                time = rtl.stamp(day[i], minute[i], 0)
                market = bid + TICK if pos is not None and pos["side"] == "short" else bid
                if prev_date is not None and date[i] != prev_date and last_flat != prev_date:
                    if pos is not None:
                        close(time, market, "fallback")
                    pending = None
                    last_flat = prev_date
                prev_date = date[i]
                bar_min = minute[i] // 30 * 30
                if bar_min >= cutoffs.get(date[i], rtl.CUTOFF):
                    if last_flat != date[i]:
                        if pos is not None:
                            close(time, market, "flatten")
                        pending = None
                        last_flat = date[i]
                    continue
                if pos is not None:
                    if cover_next or (pos["side"] == "long" and j and index.ohlc[j - 1, 3] >= pos["target"]):
                        close(time, market, "target")
                    continue
                if bar_min < 60 or (first_submission is not None and time < first_submission):
                    pending = None
                    continue
                if j:
                    opening, high, low, closing = index.ohlc[j - 1]
                    if closing < opening:
                        pending = None
                        if high > bid:
                            pending = dict(submitted=time, requested=high, sl=low, target=2 * high - low)

        # The entry bar can qualify only when its closing quote follows entry.
        if pos is not None and pos["side"] == "short" and c[end - 1] <= pos["target"]:
            time = rtl.stamp(day[end - 1], minute[end - 1], 3)
            if time > pos["entry_time"]:
                if mode == "exact_close":
                    close(time, c[end - 1], "target")
                else:
                    cover_next = True
    if pos is not None:
        price = c[-1] + (TICK if pos["side"] == "short" else 0)
        close(rtl.stamp(day[-1], minute[-1], 3), price, "end_of_data")
    return pd.DataFrame(trades)


def verify_pairs(trades):
    shorts = trades.side.eq("short")
    stopped = trades.side.eq("long") & trades.reason.eq("sl")
    np.testing.assert_array_equal(shorts, stopped.shift(fill_value=False))
    parents = trades.loc[stopped]
    children = trades.loc[shorts]
    for child, parent in (("entry_time", "exit_time"), ("fill", "exit_price"), ("sl", "fill")):
        np.testing.assert_array_equal(children[child], parents[parent])
    assert len(parents) == len(children)
    assert (trades.entry_time.iloc[1:].to_numpy() >= trades.exit_time.iloc[:-1].to_numpy()).all()


def main():
    spec = reference.INSTRUMENTS["NQ"]
    report = reference.run_paths(spec)["report"]
    for path in (report, spec["minutes"]):
        assert digest(path) == reference.FROZEN[path], path
    native = reference.parse_report(report, spec["symbol"])
    index = load_quote_index()
    cutoffs = rtl.load_cutoffs()
    RUN.mkdir(parents=True, exist_ok=True)
    rows = []
    for mode in MODES:
        trades = simulate(index, cutoffs, mode, native.submitted.min().to_datetime64())
        if mode == "baseline":
            check_native(trades, native)
            assert len(trades) == len(native)
            print(f"Matched {len(native):,} native RTL trades.", flush=True)
        else:
            verify_pairs(trades)
        trades["session"] = trades.submitted.dt.normalize()
        signed_points = (trades.exit_price - trades.fill) * trades.side.map({"long": 1, "short": -1})
        trades["net_dollars"] = signed_points * POINT_VALUE - COST
        trades.to_csv(RUN / f"trades_{mode}.csv", index=False)
        for period, (start, stop) in PERIODS.items():
            part = trades.loc[trades.session.ge(start) & trades.session.lt(stop)]
            short = part.loc[part.side.eq("short")]
            net = part.net_dollars
            daily = part.groupby(part.exit_time.dt.normalize()).net_dollars.sum()
            rows.append(dict(mode=mode, period=period, trades=len(part), net=net.sum(),
                             daily_close_dd=max_dd(daily), closed_trade_dd=max_dd(net),
                             win_pct=100 * net.gt(0).mean(), shorts=len(short),
                             short_net=short.net_dollars.sum(), short_win_pct=100 * short.net_dollars.gt(0).mean(),
                             short_targets=short.reason.eq("target").sum(), short_stops=short.reason.eq("sl").sum()))
    results = pd.DataFrame(rows)
    results.to_csv(RUN / "comparison.csv", index=False, float_format="%.8f")
    print(results.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
