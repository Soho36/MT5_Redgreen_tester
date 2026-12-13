"""Screen the October GG fill-time split on ES, YM and RTY.

See docs/baseline/rtl-gg-continuation/MERGE_PROTOCOL.md. This describes the
original, independent runs. It does not impose a new order-entry rule.
"""
import json

import numpy as np
import pandas as pd

import analyze_rtl_vwap_cross as native
from analyze_rtl_gg_continuation import gg_by_rtl_state
from analyze_rtl_vwap import digest


def baseline(market, strategy):
    """Reconcile the native order and deal records with the EA trade ledger."""
    spec = native.INSTRUMENTS[market]
    tag = spec["tag"].replace("_rtl", f"_{strategy}")
    paths = native.run_paths(dict(spec, tag=tag))
    settings = set(line.partition("||")[0] for line in paths["ini"].read_text(encoding="utf-16").splitlines())
    colour = "Green" if strategy == "gg" else "Red"
    required = {f"Symbol={spec['symbol']}", "Period=M30", "Model=1", "RiskReward=1.0",
                "UseCandleRangeFilter=false", f"Max{colour}Run=0", "FlattenFallback=true",
                "UseEarlyCloseCalendar=true"}
    assert required <= settings, (tag, required - settings)
    completion = json.loads(paths["completed"].read_text(encoding="utf-8"))
    assert completion["tag"] == tag
    for path in (paths["ledger"], paths["stats"]):
        assert digest(path) == completion["outputs"][path.name], path
    trades = native.parse_report(paths["report"], spec["symbol"])
    ledger = pd.read_csv(paths["ledger"], sep="\t", encoding="utf-16")
    stats = pd.read_csv(paths["stats"], sep="\t", encoding="utf-16").iloc[0]
    assert len(trades) == stats.trades and stats.run_tag == tag
    assert np.isclose(trades.trade_profit.sum(), stats.net_profit, rtol=0, atol=1e-7)
    # The ES GG logger missed a fast stop and recorded the wrong signal range
    # on two overnight exits. Use the native orders and deals for all economics.
    es_gg = market == "ES" and strategy == "gg"
    assert ledger.ticket.is_unique and ledger.ticket.isin(trades.ticket).all()
    matched = trades.loc[trades.ticket.isin(ledger.ticket)]
    missing = trades.loc[~trades.ticket.isin(ledger.ticket), "entry_time"]
    assert missing.tolist() == ([pd.Timestamp("2018-07-05 01:00:20")] if es_gg else [])
    ledger = ledger.set_index("ticket").loc[matched.ticket]
    for key in ("entry_time", "exit_time"):
        stamp = pd.to_datetime(ledger[key], format="%Y.%m.%d %H:%M:%S")
        np.testing.assert_array_equal(stamp.to_numpy(), matched[key].to_numpy())
    assert (trades.submitted <= trades.entry_time).all() and (trades.entry_time <= trades.exit_time).all()
    assert (trades.entry_time.to_numpy()[1:] >= trades.exit_time.to_numpy()[:-1]).all()
    wrong_range = ~np.isclose(ledger.candle_range, matched.requested_price - matched.original_sl, rtol=0, atol=1e-8)
    expected = ["2018-07-04 18:30:20", "2020-06-30 12:30:40"] if es_gg else []
    assert matched.loc[wrong_range, "entry_time"].tolist() == pd.to_datetime(expected).tolist()
    np.testing.assert_allclose(ledger.trade_profit, matched.trade_profit, rtol=0, atol=1e-8)
    np.testing.assert_allclose(trades.trade_profit, (trades.exit_price - trades.fill_price) * spec["point_value"],
                               rtol=0, atol=1e-7)
    risk = (trades.fill_price - trades.original_sl) * spec["point_value"]
    assert (risk > 0).all()
    trades["r"] = trades.trade_profit / risk
    trades["session"] = trades.submitted.dt.normalize()
    print(f"{tag}: verified {len(trades):,} native trades, "
          f"{len(missing)} missing ledger rows, {wrong_range.sum()} wrong ledger ranges")
    return trades


def main():
    positive = 0
    for market in ("ES", "YM", "RTY"):
        start = "2018-01-01" if market == "RTY" else "2016-01-01"
        rtl = baseline(market, "rtl")
        gg = baseline(market, "gg")
        # Keep RTL's full history in case a position straddles the boundary.
        gg = gg.loc[(gg.entry_time >= start) & (gg.entry_time < "2026-10-01")]
        print(f"{market}, {start} through 2026-09-30")
        positive += int(gg_by_rtl_state(rtl, gg) > 0)
    print(f"Positive fill-time gaps in {positive} of 3 markets. Screen {'passes' if positive >= 2 else 'fails'}.")


if __name__ == "__main__":
    main()
