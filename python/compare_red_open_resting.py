"""Reconcile the paired 10-point MT5 reports for Red open short on generated M1 quotes."""
import re

import pandas as pd

from red_open_short import FEE, POINT, RUN, TICK, minutes

OLD = RUN / "mt5_20261216/redopen_full10_20261216"
NEW = RUN / "resting_20261216/rstop_full10"


def read_report(path, kind):
    orders, deals = [], []
    with path.with_suffix(".htm").open(encoding="utf-16") as report:
        for line in report:
            if "<tr bgcolor=" not in line:
                continue
            row = re.findall(r"<td[^>]*>(.*?)</td>", line)
            if len(row) == 11 and row[3] in ("sell", "sell stop"):
                assert row[3] == kind
                orders.append([row[i] for i in (0, 1, 5, 6, 8, 9)])
            elif len(row) == 13 and row[4] in ("in", "out"):
                assert row[5] == "1" and row[8:10] == ["0.00", "0.00"]
                deals.append(row)

    o = pd.DataFrame(orders, columns=["submitted", "ticket", "requested", "sl", "done", "state"])
    for col in ("submitted", "done"):
        o[col] = pd.to_datetime(o[col], format="%Y.%m.%d %H:%M:%S")
    o["bar"] = o.submitted.dt.floor("30min")
    assert o.bar.is_unique and (o.bar == o.done.dt.floor("30min")).all()
    assert o.state.isin(["filled", "canceled"]).all()
    print(kind, o.state.value_counts().to_dict())
    o = o[o.state == "filled"].copy()
    o[["requested", "sl"]] = o[["requested", "sl"]].astype(float)
    assert len(deals) == 2 * len(o) > 0
    assert all(r[3:5] == ["sell", "in"] for r in deals[::2])
    assert all(r[3:5] == ["buy", "out"] for r in deals[1::2])
    assert o.ticket.tolist() == [r[7] for r in deals[::2]]
    assert o.done.dt.strftime("%Y.%m.%d %H:%M:%S").tolist() == [r[0] for r in deals[::2]]
    o["sell"] = [float(r[6]) for r in deals[::2]]
    o["buy"] = [float(r[6]) for r in deals[1::2]]
    o["exit_time"] = [r[0] for r in deals[1::2]]
    o["gross"] = [float(r[10].replace(" ", "")) for r in deals[1::2]]
    assert (o.gross == POINT * (o.sell - o.buy)).all()
    return o.set_index("bar").drop(columns="ticket")


def main():
    def settings(path):
        return [s for s in path.with_suffix(".ini").read_text(encoding="utf-8-sig").splitlines()
                if not s.startswith(("Report=", "AuditFile="))]

    assert settings(OLD) == settings(NEW)
    assert OLD.with_suffix(".tsv").read_bytes() == NEW.with_suffix(".tsv").read_bytes()
    audit = pd.read_csv(NEW.with_suffix(".tsv"), sep="\t", encoding="utf-16")
    market = read_report(OLD, "sell")
    resting = read_report(NEW, "sell stop")
    assert market.index.equals(resting.index)
    d = market.add_prefix("market_").join(resting.add_prefix("resting_"))
    for s in ("done", "sl", "buy", "exit_time"):
        print("changed", s, (market[s] != resting[s]).sum())
    d["entry_gain"] = (resting.sell - market.sell) * POINT
    d["exit_gain"] = (market.buy - resting.buy) * POINT
    assert (d.entry_gain + d.exit_gain == resting.gross - market.gross).all()
    d["in_audit"] = d.index.isin(pd.to_datetime(audit.bar, format="%Y.%m.%d %H:%M"))
    # Check the trigger independently of both reports against the underlying M1 opens.
    times, prices = minutes()
    opens = pd.Series(prices[:, 0], index=pd.to_datetime(times, unit="s"))
    assert (resting.requested == opens.reindex(d.index) - TICK).all()
    assert (resting.sl >= resting.requested + TICK + 10).all()
    assert d.in_audit.sum() == len(audit)
    events = RUN / "range20/path_audit/points_10/NQ_1m_events.csv"
    if events.exists():
        x = pd.read_csv(events, parse_dates=["start"])
        flags = x.loc[x.rule == "fixed"].set_index("start").ambiguous
        d["sequence"] = flags.map({True: "ambiguous", False: "retained"}).reindex(d.index).fillna("outside")
        assert (d.sequence.eq("retained") == d.in_audit).all()
    for label, x in [("market", market), ("resting", resting)]:
        pnl = x.gross - FEE
        d[label + "_net"] = pnl
        balance = pnl.cumsum()
        print(label, "at trigger", (x.sell == resting.requested).sum(),
              "below", (x.sell < resting.requested).sum(),
              "gross", x.gross.sum(), "net", round(pnl.sum(), 2),
              "net wins", (pnl > 0).sum(), "net DD", round((balance.cummax().clip(lower=0) - balance).max(), 2),
              "net per trade", round(pnl.mean(), 4), "net PF", round(-pnl[pnl > 0].sum()/pnl[pnl < 0].sum(), 4),
              "net with 1 extra tick each way", round((pnl - 2 * TICK * POINT).sum(), 2))
    print(d[["entry_gain", "exit_gain"]].sum())
    group = "sequence" if "sequence" in d else "in_audit"
    print(d.groupby(group).resting_net.agg(["size", "sum"]).round(2))
    annual = d.groupby(d.index.year).agg(trades=("resting_net", "size"),
                                         market_net=("market_net", "sum"),
                                         resting_net=("resting_net", "sum"))
    print(annual.round(2))
    annual.to_csv(NEW.parent / "annual.csv", index_label="year", float_format="%.2f")
    d.to_csv(NEW.parent / "matched_trades.csv", float_format="%.2f")


if __name__ == "__main__":
    main()
