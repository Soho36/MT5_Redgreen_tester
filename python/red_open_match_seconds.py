"""Revisit ambiguous minute trades on the same MNQ tape at one-second resolution."""
import numpy as np
import pandas as pd

import red_open_ambiguity as audit
import red_open_range as rr
import red_open_short as base

SOURCE = audit.RUN / "points_10"


def profit_signs(prices, minimum):
    """All possible net signs with level fills, gaps at open and arbitrary revisits.

    At a possible entry, a surviving short must have the maximum high through
    this second as stop. Otherwise the high either preceded entry (making it
    the stop) or followed entry (stopping the short). The high-low-close path
    realizes that maximum stop without a subsequent retouch if close < high.
    """
    top = prices[0, 0]
    arm, trigger = top + minimum, top - base.TICK
    signs = set()
    for i, (o, h, low, c) in enumerate(prices):
        known = max(top, o)
        top = max(known, h)
        if top < arm or low > trigger:
            continue
        gap = known >= arm and o <= trigger
        if h >= known:
            # Crossing then revisiting the high within this second is possible.
            signs.add("loss")
        if not (gap and h >= known) and c < top:
            entry = o if gap else trigger
            if (entry - prices[-1, 3]) * base.POINT > base.FEE and not (prices[i+1:, 1] >= top).any():
                signs.add("win")
            else:
                signs.add("loss")
        # Only a low before first qualification followed by a close above
        # the trigger can leave this second without entering.
        if known >= arm or c <= trigger:
            return signs
    return signs | {"no trade"}


def events(name):
    x = pd.read_csv(SOURCE / f"{name}_events.csv", parse_dates=["start"])
    return x[x.ambiguous & x.baseline].copy()


def main():
    out = SOURCE / "matched"
    out.mkdir(exist_ok=True)
    t, prices = base.seconds()
    bars = rr.prepare(t, prices, "2016-01-01").set_index("start")
    m = events("MNQ_1m")
    s = pd.read_csv(SOURCE / "MNQ_1s_events.csv", parse_dates=["start"])
    trades = pd.read_csv(rr.RUN / "MNQ_1s_trades.csv", parse_dates=["start", "time"])
    trade_keys = {"10pt": "fixed", "30%": "30%", "30%_floor5": "floor5"}
    trades = trades[trades.rule.isin(trade_keys)].copy()
    trades["rule"] = trades.rule.map(trade_keys)
    matched = m.merge(s, on=["start", "rule"], how="left", suffixes=("_m", "_s"), validate="1:1")
    matched = matched.merge(trades[["start", "rule", "time"]], how="left", on=["start","rule"], validate="1:1")
    rows = []
    for row in matched.itertuples():
        bar = bars.loc[row.start]
        p = prices[int(bar["first"]):int(bar["end"])]
        assert row.minimum_m == row.minimum_s and row.baseline_s
        signs = profit_signs(p, row.minimum_m)
        replay, = base.replay(base.path(p, "high_first").ravel(), {"test": row.minimum_m})
        assert "no trade" not in signs and ("win" if row.net_s > 0 else "loss") in signs
        if not row.ambiguous_s:
            assert len(signs) == 1
            assert (replay[5], replay[3], replay[9]) == (row.entry_s, row.stop_s, row.exit_s)
        rows.append(dict(start=row.start, rule=row.rule, minimum=row.minimum_m, minute_net=row.net_m,
                         second_entry_time=row.time, second_entry=row.entry_s, second_stop=row.stop_s,
                         second_exit=row.exit_s, second_net=row.net_s, second_ambiguous=row.ambiguous_s,
                         sign=next(iter(signs)) if len(signs)==1 else "uncertain"))
    results = pd.DataFrame(rows)
    results.to_csv(out/"matched_trades.csv", index=False)
    summary = []
    for rule, g in results.groupby("rule"):
        for split, y in (("all",g), ("resolved",g[~g.second_ambiguous]), ("ambiguous",g[g.second_ambiguous])):
            summary.append(dict(rule=rule, split=split, trades=len(y), wins=(y.sign=="win").sum(),
                                losses=(y.sign=="loss").sum(), uncertain=(y.sign=="uncertain").sum(),
                                modeled_wins=(y.second_net>0).sum(), modeled_net=y.second_net.sum(),
                                original_wins=(y.minute_net>0).sum(), original_net=y.minute_net.sum()))
    table = pd.DataFrame(summary)
    table.to_csv(out/"summary.csv", index=False, float_format="%.2f")
    print(table.round(2).to_string(index=False))
    nq = events("NQ_1m")
    nq = nq[(nq.rule=="fixed") & (nq.start>="2020-01-01")]
    print("NQ excluded, same-time MNQ bars available:",len(nq),nq.start.isin(bars.index).sum())


if __name__ == "__main__":
    main()
