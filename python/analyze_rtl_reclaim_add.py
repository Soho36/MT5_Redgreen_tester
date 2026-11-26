"""Verify the independent native add against M1 OHLC, then combine its deals with RTL."""
import json

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_regression_slope import PERIODS, SYMBOL, metrics
from analyze_rtl_retest_scale_in import minute_context
from analyze_rtl_vwap_cross import parse_report
from prepare_rtl_cost_floor import sha
from rtl_sell_limit_fade import CACHE
from run_rtl_reclaim_add import RUN, TAG, baseline


def replay(base, bars):
    minute, m30 = minute_context(bars)
    start = np.flatnonzero(np.r_[True, minute[1:]//30 != minute[:-1]//30])
    low = np.minimum.reduceat(bars["l"], start)
    slots = m30.index.to_numpy()
    first, close, cutoff = (m30[k].to_numpy() for k in ("first_min", "close", "cutoff"))
    decisions, fills = [], []
    for t in base.itertuples():
        breakout = int(t.entry_time.timestamp())//1800
        finish = int(t.exit_time.timestamp())
        target = 2*t.fill_price-t.original_sl
        confirm = slots.searchsorted(breakout+1)
        ready = confirm+1
        if (ready >= len(slots) or slots[confirm] != breakout+1 or slots[ready] != breakout+2
                or slots[ready]//48 != breakout//48 or first[ready]*60 >= finish
                or (slots[ready]%48)*30 >= cutoff[ready] or not t.fill_price < close[confirm] < target):
            continue
        decisions.append((t.ticket, slots[ready]*1800, "confirmed", 0., 0.))
        for b in range(ready+1, len(slots)):
            # In sparse minutes MT5's first quote may be stamped :01 or :30.
            # A completed target bar exits the parent on that opening quote.
            if (first[b]*60 >= finish or close[b-1] >= target or slots[b]//48 != breakout//48
                    or (slots[b]%48)*30 >= cutoff[b]):
                break
            if slots[b-1]+1 != slots[b] or not low[b-1] <= t.fill_price < close[b-1]:
                continue
            i = start[b]
            ask, stop = bars["o"][i]+.25, low[b-1]-.25
            take = bars["o"][i] > stop and ask < target and ask-stop <= target-ask
            decisions.append((t.ticket, slots[b]*1800, "filled" if take else "skip", ask, stop))
            if take:
                last = minute.searchsorted(finish//60)
                assert minute[last] == finish//60
                hits = np.flatnonzero(bars["l"][i:last] <= stop)
                # Only quotes up to the parent's exit can trigger the add stop.
                # A surviving retest bar's low exceeds the original stop, so the
                # add stop is at least as high as the parent's on this tick grid.
                assert stop >= t.original_sl
                touched_at_exit = (bars["o"][last] <= stop or t.exit_comment.startswith("sl"))
                stopped = bool(len(hits) or touched_at_exit)
                exit_min = minute[i+hits[0]] if len(hits) else minute[last]
                fills.append((t.ticket, first[b], ask, stop, exit_min, stop if stopped else t.exit_price, stopped))
            break
    return (pd.DataFrame(decisions, columns=["parent", "bar", "stage", "ask", "stop"]),
            pd.DataFrame(fills, columns=["parent", "minute_in", "fill", "stop", "minute_out", "out", "stopped"]))


def main():
    base = baseline()
    base["net_cents"] = (100*base.trade_profit).round().astype(int)-105
    completed = json.loads((RUN / (TAG + ".completed.json")).read_text())
    for path, expected in completed["outputs"].items():
        assert sha(RUN / path) == expected
    actual = pd.read_csv(RUN / (TAG + "_decisions.tsv"), sep="\t")
    stats = pd.read_csv(RUN / (TAG + "_stats.tsv"), sep="\t").iloc[0]
    deals = parse_report(RUN / (TAG + ".htm"), SYMBOL, entry_type="buy")
    assert stats.failures == 0 and stats.parents == len(base)
    assert stats.trades == len(deals) and stats.gross == deals.trade_profit.sum()
    np.testing.assert_array_equal(2*(deals.exit_price-deals.fill_price), deals.trade_profit)
    decisions, fills = replay(base, e.load_minutes(CACHE))
    pd.testing.assert_frame_equal(decisions, actual[decisions.columns], check_dtype=False)
    entered = actual.loc[actual.stage.eq("filled")]
    assert entered.parent.is_unique and entered.order.is_unique
    np.testing.assert_array_equal(entered.order, deals.ticket)
    for col, ref in (("fill_price", "fill"), ("original_sl", "stop"), ("exit_price", "out")):
        np.testing.assert_array_equal(deals[col], fills[ref])
    for col, ref in (("entry_time", "minute_in"), ("exit_time", "minute_out")):
        np.testing.assert_array_equal(deals[col].to_numpy("datetime64[m]").astype("int64"), fills[ref])
    np.testing.assert_array_equal(deals.exit_comment.str.startswith("sl"), fills.stopped)
    np.testing.assert_array_equal(fills.parent, entered.parent)
    base_by_id = base.set_index("ticket")
    parent = base_by_id.loc[fills.parent].reset_index()
    assert deals.exit_time.le(parent.exit_time).all()
    pd.testing.assert_series_equal(deals.exit_time[~fills.stopped], parent.exit_time[~fills.stopped])
    adds = deals.assign(parent=fills.parent, net_cents=(100*deals.trade_profit).round().astype(int)-105)
    adds.to_csv(RUN / "verified_adds.csv", index=False)
    baskets = base.copy()
    baskets["net_cents"] += baskets.ticket.map(adds.set_index("parent").net_cents).fillna(0).astype(int)
    rows = []
    for era, (begin, end) in PERIODS.items():
        mask = base.submitted.ge(begin) & base.submitted.lt(end)
        ids = base.ticket[mask]
        stages = decisions[decisions.parent.isin(ids)].stage.value_counts()
        a = adds[adds.parent.isin(ids)]
        legs = pd.concat([base.loc[mask, ["exit_time", "net_cents"]], a[["exit_time", "net_cents"]]])
        closed = legs.groupby("exit_time", as_index=False).net_cents.sum()
        result = metrics(baskets[mask])
        rows.append(dict(period=era, parents=int(mask.sum()), confirmed=stages.get("confirmed", 0),
                         skipped=stages.get("skip", 0), adds=len(a), stops=int(a.exit_comment.str.startswith("sl").sum()),
                         winners=int(a.net_cents.gt(0).sum()), add_net=a.net_cents.sum()/100,
                         baseline=metrics(base[mask])["net"], baseline_dd=metrics(base[mask])["closed_dd"],
                         combined=result["net"], basket_dd=result["closed_dd"], deal_dd=metrics(closed)["closed_dd"],
                         basket_pf=result["profit_factor"]))
    summary = pd.DataFrame(rows)
    summary.to_csv(RUN / "comparison.csv", index=False)
    print(summary.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
