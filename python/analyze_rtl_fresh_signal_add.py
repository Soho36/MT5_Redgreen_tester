"""Reconcile the two-lot netting run and replay its add orders from minute prices."""
import json
import argparse

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_regression_slope import PERIODS, metrics
from analyze_rtl_retest_scale_in import minute_context
from prepare_rtl_cost_floor import sha
from rtl_sell_limit_fade import CACHE
from run_rtl_fresh_signal_add import EVERY_RED_RUN, EVERY_RED_TAG, RUN, TAG
from run_rtl_reclaim_add import baseline


def replay(base, bars, every_red=False):
    minutes, m30 = minute_context(bars)
    slots = m30.index.to_numpy()
    first = minutes.searchsorted(m30.first_min)
    last = np.r_[first[1:], len(minutes)]
    o, h, l, c = (bars[k] for k in "ohlc")
    lows = np.minimum.reduceat(l, first)
    highs = m30.high.to_numpy()
    order_count = 0
    fills = []
    low_first = e.low_first(o, c)
    for parent in base.itertuples():
        entry = int(parent.entry_time.timestamp())
        finish = int(parent.exit_time.timestamp())
        target = 2*parent.fill_price-parent.original_sl
        start = slots.searchsorted(entry//1800, side="right")
        end = slots.searchsorted(finish//1800, side="right")
        pending = added = None
        finished = False
        for b in range(start, end):
            i = first[b]
            # Broker processes existing stops on the opening quote before the
            # EA sees a new red bar or exits the parent at market.
            if pending is not None and o[i] >= pending[0]:
                added = (*pending, minutes[i])
                pending = None
            if added is not None and o[i] <= added[1]:
                fills.append((parent.ticket, *added, minutes[i], added[1]))
                finished = True
                break
            open_exit = minutes[i] == finish//60 and not parent.exit_comment.startswith("sl")
            if open_exit or minutes[i]*60 >= finish or o[i] <= parent.original_sl:
                break
            p = first[b-1]
            if (added is None and slots[b-1]*1800 >= entry and slots[b-1]//48 == slots[b]//48
                    and c[i-1] < o[p] and 60 <= (slots[b]%48)*30 < m30.cutoff.iat[b]):
                pending = None
                hi, lo = highs[b-1], lows[b-1]
                geometry_ok = lo>parent.fill_price and hi<target and hi-lo<=target-hi
                if hi>o[i] and (every_red or geometry_ok):
                    pending = (hi, lo)
                    order_count += 1
            if pending is None and added is None:
                continue
            bound = min(last[b], minutes.searchsorted(finish//60, side="right"))
            if added is None:
                active = np.flatnonzero((h[i:bound]>=pending[0]) | (l[i:bound]<=parent.original_sl))
            else:
                active = np.flatnonzero(l[i:bound]<=added[1])
            for m in i+active:
                for k, bid in enumerate(e.path(o[m], h[m], l[m], c[m], low_first[m])):
                    if m == i and k == 0:
                        continue
                    if pending is not None and bid >= pending[0]:
                        added = (*pending, minutes[m])
                        pending = None
                    if added is not None and bid <= added[1]:
                        fills.append((parent.ticket, *added, minutes[m], added[1]))
                        finished = True
                        break
                    if bid <= parent.original_sl or (minutes[m]==finish//60 and not parent.exit_comment.startswith("sl")):
                        break
                if finished:
                    break
                if added is not None:
                    # A resting add can fill and then stop later in the same
                    # bar on a minute that never reaches its entry again.
                    later = np.flatnonzero(l[m+1:bound]<=added[1])
                    if len(later):
                        stop_min = minutes[m+1+later[0]]
                        fills.append((parent.ticket, *added, stop_min, added[1]))
                        finished = True
                    break
            if finished:
                break
        if added is not None and not finished:
            fills.append((parent.ticket, *added, finish//60, parent.exit_price))
    return order_count, pd.DataFrame(fills, columns=["parent","price","stop","entry_min","exit_min","exit_price"])


def main(every_red=False):
    run, tag = (EVERY_RED_RUN, EVERY_RED_TAG) if every_red else (RUN, TAG)
    base = baseline()
    record = json.loads((run / (tag+".completed.json")).read_text())
    for name, digest in record["outputs"].items():
        assert sha(run / name) == digest
    deals = pd.read_csv(run / (tag+"_deals.tsv"), sep="\t", keep_default_na=False)
    stats = pd.read_csv(run / (tag+"_check.tsv"), sep="\t").iloc[0]
    assert stats.errors==0 and stats.gross==deals.profit.sum()
    buys = deals.loc[deals.side.eq(0)]
    sells = deals.loc[deals.side.eq(1)]
    assert len(sells)==stats.exits and len(buys)+len(sells)==len(deals)
    assert buys.volume.eq(1).all() and buys.inout.eq(0).all() and sells.inout.eq(1).all()
    balance = deals.volume.where(deals.side.eq(0), -deals.volume).groupby(deals.position).cumsum()
    assert balance.between(0,2).all() and balance.groupby(deals.position).last().eq(0).all()
    originals = buys.loc[~buys.comment.eq("fresh_entry")].set_index("position")
    parent_out = sells.loc[~sells.comment.eq("add_stop")].set_index("position").loc[originals.index]
    assert originals.index.is_unique and parent_out.index.is_unique and len(base)==len(originals)
    for col, native in (("entry_time", originals.time), ("exit_time", parent_out.time)):
        np.testing.assert_array_equal(base[col].to_numpy("datetime64[s]").astype("int64"), native)
    np.testing.assert_array_equal(base.fill_price, originals.price)
    np.testing.assert_array_equal(base.exit_price, parent_out.price)
    base.index = originals.index
    adds = buys.loc[buys.comment.eq("fresh_entry")].set_index("position").copy()
    assert adds.index.is_unique
    stopped = sells.loc[sells.comment.eq("add_stop")].set_index("position")
    assert stopped.index.is_unique and stopped.index.isin(adds.index).all()
    paired_out = parent_out.loc[adds.index].copy()
    assert paired_out.loc[~paired_out.index.isin(stopped.index),"volume"].eq(2).all()
    paired_out.update(stopped[["price","time"]])
    adds["exit_price"] = paired_out.price
    adds["exit_time"] = paired_out.time
    adds["parent"] = base.loc[adds.index,"ticket"]
    count, expected = replay(base.reset_index(drop=True), e.load_minutes(CACHE), every_red=every_red)
    assert count == stats.placed, (count, stats.placed)
    for field, observed in (("parent",adds.parent), ("price",adds.price), ("entry_min",adds.time//60),
                            ("exit_min",adds.exit_time//60), ("exit_price",adds.exit_price)):
        np.testing.assert_array_equal(expected[field], observed)
    adds["stop"] = expected.stop.to_numpy()
    adds["stopped"] = adds.index.isin(stopped.index)
    adds["gross"] = 2*(adds.exit_price-adds.price)
    adds["net_cents"] = (adds.gross*100).astype(int)-105
    base["net_cents"] = (base.trade_profit*100).astype(int)-105
    total = base.copy()
    total["net_cents"] += adds.net_cents.reindex(base.index,fill_value=0)
    np.testing.assert_allclose(deals.groupby("position", sort=False).profit.sum(),
                               base.trade_profit+adds.gross.reindex(base.index,fill_value=0), atol=.011, rtol=0)
    adds.to_csv(run/"verified_adds.csv")
    rows = []
    for period, (begin,end) in PERIODS.items():
        selected = base.submitted.ge(begin)&base.submitted.lt(end)
        a = adds.loc[adds.index.isin(base.index[selected])]
        base_metric, combined = metrics(base[selected]), metrics(total[selected])
        rows.append(dict(period=period, parents=int(selected.sum()), adds=len(a), add_stops=a.stopped.sum(),
                         add_net=a.net_cents.sum()/100, base_net=base_metric["net"], combined_net=combined["net"],
                         base_dd=base_metric["closed_dd"], combined_dd=combined["closed_dd"],
                         combined_pf=combined["profit_factor"]))
    result = pd.DataFrame(rows)
    result.to_csv(run/"comparison.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--every-red", action="store_true")
    main(parser.parse_args().every_red)
