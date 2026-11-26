"""Reconcile native per-contract exits and independently replay all red breakouts."""
import json

import numpy as np
import pandas as pd

import rtl_weekly_engine as e
from analyze_rtl_regression_slope import PERIODS, metrics
from analyze_rtl_retest_scale_in import minute_context
from prepare_rtl_cost_floor import sha
from rtl_sell_limit_fade import CACHE
from run_rtl_every_red import RUN, TAG
from run_rtl_reclaim_add import baseline


def replay(bars, green=False):
    """Every red (or, with green=True, every green) M30 breakout as an independent contract."""
    minute, m30 = minute_context(bars)
    slots = m30.index.to_numpy()
    first = minute.searchsorted(m30.first_min)
    end = np.r_[first[1:], len(minute)]
    o, h, l, c = (bars[k] for k in "ohlc")
    hi = np.maximum.reduceat(h, first)
    lo = np.minimum.reduceat(l, first)
    cutoffs = m30.cutoff.to_numpy()
    low_first = e.low_first(o,c)
    # Tester uses the June 7-9 bars as warmup.
    begin = int(np.searchsorted(bars["date"][first], 20100610))
    finish = int(np.searchsorted(bars["date"][first], 20261001))
    pending = None
    open_legs = {}
    results = []
    placed = 0

    def close_leg(signal, m, price, reason):
        order, entry_min = open_legs.pop(signal)
        results.append((*order, entry_min, minute[m], price, reason))

    def tick(m, price):
        nonlocal pending
        for signal, (order, _) in list(open_legs.items()):
            if price <= order[3]:
                close_leg(signal,m,order[3],"s")
        if pending is not None and price >= pending[2]:
            open_legs[pending[0]] = (pending, minute[m])
            pending = None

    for b in range(begin, finish):
        i, prev = first[b], b-1
        tick(i,o[i])
        bar_min = slots[b]%48*30
        locked = bar_min >= cutoffs[b]
        if locked or slots[b]//48 != slots[prev]//48:
            pending = None
            for signal in list(open_legs):
                close_leg(signal,i,o[i],"f")
        if locked:
            continue
        for signal, (order, _) in list(open_legs.items()):
            if c[i-1] >= 2*order[2]-order[3]:
                close_leg(signal,i,o[i],"t")
        if bar_min < 60:
            pending = None
        elif (c[i-1] > o[first[prev]]) if green else (c[i-1] < o[first[prev]]):
            pending = None
            if hi[prev] > o[i]:
                pending = (slots[prev]*1800, minute[i], hi[prev], lo[prev])
                placed += 1
        if pending is None and not open_legs:
            continue
        # Include the pending contract's future stop in the scan so a fill
        # and reversal within the same M30 bar are processed in quote order.
        stop_levels = [order[3] for order, _ in open_legs.values()]
        if pending is not None:
            stop_levels.append(pending[3])
        relevant = l[i:end[b]] <= max(stop_levels)
        if pending is not None:
            relevant |= h[i:end[b]] >= pending[2]
        for m in i + np.flatnonzero(relevant):
            for k, price in enumerate(e.path(o[m],h[m],l[m],c[m],low_first[m])):
                if m != i or k:
                    tick(m,price)
    assert not open_legs
    return placed, pd.DataFrame(results, columns=["signal","submitted_min","entry","stop","entry_min","exit_min","exit","reason"])


def drawdown(trades):
    # Same-quote exits share a balance observation independent of ticket order.
    return metrics(trades.groupby("exit_time",as_index=False).net_cents.sum())["closed_dd"]


def main():
    verify(RUN, TAG, baseline())


def verify(RUN, TAG, b, green=False):
    """Reconcile a native independent-contract run, replay it from minutes and compare with its one-position control."""
    check = json.loads((RUN/(TAG+".completed.json")).read_text())
    for path, digest in check["outputs"].items():
        assert sha(RUN/path) == digest
    d = pd.read_csv(RUN/(TAG+"_deals.tsv"),sep="\t").sort_values("deal")
    stats = pd.read_csv(RUN/(TAG+"_stats.tsv"),sep="\t").iloc[0]
    assert stats.errors==0 and d.volume.eq(1).all()
    buys = d.loc[d.side.eq(0)].copy().set_index("order")
    sells = d.loc[d.side.eq(1)].copy()
    assert buys.inout.eq(0).all() and sells.inout.eq(1).all() and len(d)==2*len(buys)
    assert len(buys)==len(sells)==stats.exits and buys.comment.str.startswith("b").all()
    sells["reason"] = sells.comment.str[0]
    assert sells.reason.isin(["s","f","t"]).all()
    sells.index = sells.comment.str[1:].astype(int)
    assert sells.index.is_unique and set(sells.index)==set(buys.index)
    net_volume = d.volume.where(d.side.eq(0),-d.volume).cumsum()
    assert net_volume.min()>=0 and net_volume.iat[-1]==0 and net_volume.max()==stats.peak
    buys["overlap"] = net_volume.loc[d.side.eq(0)].to_numpy()-1
    buys["signal"] = buys.comment.str[1:].astype(int)
    t = buys[["signal","overlap","time","price"]].rename(columns={"time":"entry_time","price":"entry"})
    t["exit_time"], t["exit"], t["reason"] = sells.time, sells.price, sells.reason
    t["booked_cents"] = (100*sells.profit).round().astype(int)-105
    assert t.exit_time.ge(t.entry_time).all()
    t = t.set_index("signal").sort_index()
    t["gross"] = 2*(t.exit-t.entry)
    # MT5 books partial netting exits at average cost, whereas each RTL leg
    # has its own entry. The two books must reconcile whenever exposure is flat.
    average, volume = 0., 0
    unrounded = []
    for deal in d.itertuples():
        if deal.side == 0:
            average = (average*volume+deal.price)/(volume+1)
            volume += 1
            gross = 0.
        else:
            gross = 2*(deal.price-average)
            volume -= 1
        assert abs(deal.profit-gross) <= .0050001
        unrounded.append(gross)
    leg_pnl = pd.Series(0.,index=d.index)
    leg_pnl.loc[d.side.eq(1)] = buys.signal.loc[sells.index].map(t.gross).to_numpy()
    np.testing.assert_allclose(leg_pnl.cumsum()[net_volume.eq(0)],np.cumsum(unrounded)[net_volume.eq(0)],
                               atol=.00001,rtol=0)
    assert abs(d.profit.sum()-stats.gross)<.00001
    t["net_cents"] = (100*t.gross).round().astype(int)-105
    placed, expected = replay(e.load_minutes(CACHE), green)
    assert placed==stats.placed
    expected = expected.set_index("signal").sort_index()
    np.testing.assert_array_equal(expected.index,t.index)
    for col in ("entry","exit","reason"):
        np.testing.assert_array_equal(t[col],expected[col])
    np.testing.assert_array_equal(t.entry_time//60,expected.entry_min)
    np.testing.assert_array_equal(t.exit_time//60,expected.exit_min)
    t["submitted"] = pd.to_datetime(expected.submitted_min*60,unit="s")
    t["stop"] = expected.stop
    t["target"] = 2*t.entry-t.stop
    b = b[b.submitted.lt("2026-10-01")].copy()
    # Submission minute is unique per strategy and ties each fill to its red signal.
    original = b.set_index(b.submitted.dt.floor("min"))
    matched = t.set_index("submitted").loc[original.index]
    for native,col in (("entry","fill_price"),("stop","original_sl"),("exit","exit_price")):
        np.testing.assert_array_equal(matched[native],original[col])
    for col in ("entry_time","exit_time"):
        np.testing.assert_array_equal(matched[col],original[col].to_numpy("datetime64[s]").astype("int64"))
    t["extra"] = ~t.submitted.isin(original.index)
    b["net_cents"] = (b.trade_profit*100).round().astype(int)-105
    rows = []
    for era,(begin,end) in PERIODS.items():
        p = t[t.submitted.ge(begin)&t.submitted.lt(end)]
        base = b[b.submitted.ge(begin)&b.submitted.lt(end)]
        extra = p[p.extra]
        assert p.net_cents.sum() == base.net_cents.sum()+extra.net_cents.sum()
        rows.append(dict(period=era,base=len(base),trades=len(p),extra=len(extra),
                         overlap=int(p.overlap.gt(0).sum()),peak=int(p.overlap.max()+1),
                         base_net=base.net_cents.sum()/100,net=p.net_cents.sum()/100,extra_net=extra.net_cents.sum()/100,
                         base_dd=drawdown(base),dd=drawdown(p),
                         broker_dd=drawdown(p.assign(net_cents=p.booked_cents)),pf=metrics(p)["profit_factor"]))
    t.to_csv(RUN/"verified_trades.csv")
    summary = pd.DataFrame(rows)
    summary.to_csv(RUN/"comparison.csv",index=False)
    print(summary.to_string(index=False))
    return t, summary


if __name__ == "__main__":
    main()
