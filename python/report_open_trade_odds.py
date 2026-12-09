"""RTL open-trade odds and mean gross R gained by holding versus an exact-level exit.

Quotes identify a crossing before the trade exits. The comparison exit is valued
at the specified threshold, or at 0R for a return to entry. The reported 95%
half-width is approximate and treats trades within each event as independent.
"""
import json

import numpy as np
import pandas as pd

from analyze_instrument_baseline import COST, load
from analyze_trade_paths import BASELINE, PV, RECORD, RUN, TAG, first, sha256


def observations():
    ledger = RUN / f"runband_{TAG}_1.00.csv"
    ticks = RUN / f"ticks_{TAG}.bin"
    hashes = json.loads((RUN / f"{TAG}.completed.json").read_text())["outputs"]
    assert sha256(ledger) == hashes[ledger.name] == sha256(BASELINE)
    assert sha256(ticks) == hashes[ticks.name]
    trades = load(ledger)
    paths = np.memmap(ticks, dtype=RECORD, mode="r")
    starts = np.r_[0, np.flatnonzero(np.diff(paths["ticket"])) + 1]
    assert np.array_equal(paths["ticket"][starts], trades.ticket)
    rows = []
    for trade, start, end in zip(trades.itertuples(), starts, np.r_[starts[1:], len(paths)], strict=True):
        if trade.entry.year < 2016:
            continue
        path = paths[start:end]
        assert tuple(path["t"][:2]) == (-1, -2)
        fill, stop = path["p"][:2]
        risk = fill - stop
        assert risk == trade.candle_range and risk > 0
        # A first crossing on the exit quote cannot inform an open-position decision.
        open_quotes = path[2:][path["t"][2:] < trade.exit.value // 1_000_000]
        current_r = (open_quotes["p"] - fill) / risk
        final_r = trade.trade_profit / (risk * PV)
        events = {"entry": 0.0}
        for level in (-0.75, -0.5, 0.5, 1.0):
            i = first(current_r <= level if level < 0 else current_r >= level) if len(current_r) else -1
            if i < 0:
                continue
            events[f"first {level:+g}R"] = level
            if level in (-0.5, 1.0) and i + 1 < len(current_r):
                later = current_r[i + 1:]
                j = first(later >= 0 if level < 0 else later <= 0)
                if j >= 0:
                    events[f"{level:+g}R then back to entry"] = 0.0
        for event, level_r in events.items():
            rows.append((event, trade.entry.year, trade.trade_profit > COST, final_r == -1,
                         final_r - level_r))
    return pd.DataFrame(rows, columns=["event", "year", "net_win", "stop", "holding_from_level_r"])


if __name__ == "__main__":
    data = observations()
    for period, group in (("2016-19", data[data.year < 2020]), ("2020-26", data[data.year >= 2020]),
                          ("2016-26", data)):
        events = group.groupby("event")
        table = events.agg(trades=("net_win", "size"), net_win=("net_win", "mean"),
                           stop=("stop", "mean"), mean_holding_from_level_r=("holding_from_level_r", "mean"))
        table["approx_95_half_width_r"] = 1.96 * events.holding_from_level_r.sem()
        print(period)
        print(table.round(4).to_string())
