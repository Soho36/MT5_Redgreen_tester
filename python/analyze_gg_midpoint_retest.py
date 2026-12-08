"""Verify GG breakout/limit ordering against the M1 source and summarize native deals."""
import json

import numpy as np
import pandas as pd

import analyze_gg_vwap as gg
import rtl_weekly_engine as e
from analyze_rtl_vwap_cross import economics, parse_report
from audit_granularity_ledgers import digest
from prepare_gg_midpoint_retest import BASE, CONTROL, RUN, TAGS
from rtl_sell_limit_fade import CACHE
from verify_gg_vwap_ea import PERIODS, metrics


class MinuteHistory:
    def __init__(self):
        bars = self.bars = e.load_minutes(CACHE)
        self.time = bars["day"] * 1440 + bars["minute"]
        self.low_first = e.low_first(bars["o"], bars["c"])
        slots = self.time // 30
        self.first = np.flatnonzero(np.r_[True, slots[1:] != slots[:-1]])
        self.slots = slots[self.first]
        self.high = np.maximum.reduceat(bars["h"], self.first)
        self.low = np.minimum.reduceat(bars["l"], self.first)

    def quotes(self, i):
        b = self.bars
        return e.path(b["o"][i], b["h"][i], b["l"][i], b["c"][i], self.low_first[i])

    def check_orders(self, orders, deals, *, green=True, target_from_high=False):
        b = self.bars
        signal = orders.signal_bar.to_numpy() // 1800
        s = np.searchsorted(self.slots, signal)
        np.testing.assert_array_equal(self.slots[s], signal)
        body = b["c"][self.first[s + 1] - 1] - b["o"][self.first[s]]
        assert ((body > 0) if green else (body < 0)).all()
        np.testing.assert_array_equal(self.high[s], orders.high)
        np.testing.assert_array_equal(self.low[s], orders.low)
        midpoint = np.floor((orders.high + orders.low) * 2 + 0.5) / 4
        np.testing.assert_array_equal(orders.entry, midpoint)
        reference = orders.high if target_from_high else midpoint
        np.testing.assert_array_equal(orders.threshold, 2 * reference - orders.low)
        assert (orders.bid > orders.high).all()
        activated = orders.activated.to_numpy() // 60
        a = np.searchsorted(self.time, activated)
        np.testing.assert_array_equal(self.time[a], activated)
        by_ticket = deals.set_index("ticket")
        fills = by_ticket.entry_time.to_numpy("datetime64[m]").astype("int64")
        fill_minute = dict(zip(by_ticket.index, np.searchsorted(self.time, fills), strict=True))
        assert by_ticket.index.isin(orders.ticket).all()
        same_minute = 0
        for row, start, i in zip(orders.itertuples(), self.first[s + 1], a, strict=True):
            assert i >= start and not np.any(b["h"][start:i] > row.high), row
            quotes = self.quotes(i)
            k = next(k for k, bid in enumerate(quotes) if bid > row.high)
            assert quotes[k] == row.bid, row
            if row.ticket not in fill_minute:
                continue
            j = fill_minute[row.ticket]
            assert j >= i
            # The custom symbol quotes a one-tick spread. Only quotes after
            # activation can execute the buy, including within that same minute.
            eligible = [bid for bid in quotes[k + 1:] if bid + .25 <= row.entry]
            if j == i:
                assert eligible, row
                same_minute += 1
            else:
                assert not eligible and not np.any(b["l"][i + 1:j] + .25 <= row.entry), row
                assert b["l"][j] + .25 <= row.entry, row
        return same_minute


def verify(mode, tag, history):
    completed = json.loads((RUN / (tag + ".completed.json")).read_text())
    for name, checksum in completed["outputs"].items():
        assert digest(RUN / name) == checksum
    stats = pd.read_csv(RUN / (tag + "_stats.csv"), sep="\t", encoding="utf-16").iloc[0]
    orders = pd.read_csv(RUN / (tag + "_orders.csv"), sep="\t", encoding="utf-16")
    assert orders.ticket.is_unique and len(orders) == stats.placed and stats.failures == 0
    deals = parse_report(RUN / (tag + ".htm"), gg.SPEC["symbol"], "buy limit")
    assert len(deals) == stats.trades and deals.trade_profit.sum() == stats.gross
    np.testing.assert_array_equal(deals.trade_profit, 2 * (deals.exit_price - deals.fill_price))
    same_minute = history.check_orders(orders, deals)
    trades = deals.merge(orders, on="ticket", how="left", validate="one_to_one")
    np.testing.assert_array_equal(trades.submitted, pd.to_datetime(trades.activated, unit="s"))
    assert trades.entry_time.gt(trades.submitted).all()
    np.testing.assert_array_equal(trades.fill_price, trades.entry)
    np.testing.assert_array_equal(trades.original_sl, trades.low)
    stopped = trades.exit_comment.str.startswith("sl")
    np.testing.assert_array_equal(trades.loc[stopped, "exit_price"], trades.loc[stopped, "low"])
    tp = trades.exit_comment.str.startswith("tp")
    assert bool(tp.any()) == (mode == "fixed")
    np.testing.assert_array_equal(trades.loc[tp, "exit_price"], trades.loc[tp, "threshold"])
    print(f"{mode}: verified {len(orders)} activations, {len(trades)} fills, "
          f"{same_minute} fills in the breakout minute.")
    return trades, pd.to_datetime(orders.activated, unit="s")


def main():
    history = MinuteHistory()
    calendar = gg.nq_calendar()
    control_report = BASE / (CONTROL + ".htm")
    assert digest(control_report) == gg.FROZEN[control_report]
    runs = {"GG breakout": (parse_report(control_report, gg.SPEC["symbol"]), None)}
    for mode, tag in TAGS.items():
        runs[mode] = verify(mode, tag, history)
    rows = []
    for mode, (trades, activations) in runs.items():
        data = economics(trades, gg.SPEC)
        if activations is not None:
            data.to_csv(RUN / f"trades_{mode}.csv", index=False)
        for period, (start, end) in PERIODS.items():
            part = data[data.session.ge(start) & data.session.lt(end)]
            m = metrics(part, calendar[(calendar >= start) & (calendar < end)])
            if mode == "GG breakout" and period in gg.PUBLISHED:
                count, net = gg.PUBLISHED[period]
                assert m["trades"] == count and round(m["net_dollars"], 2) == net
            placed = None if activations is None else int((activations.ge(start) & activations.lt(end)).sum())
            rows.append(dict(period=period, strategy=mode, **m, limits_placed=placed,
                             win_pct=100 * part.net_dollars.gt(0).mean(), gross=part.trade_profit.sum()))
    result = pd.DataFrame(rows)
    result.to_csv(RUN / "comparison.csv", index=False)
    print(result.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
