"""Reconcile the independent-contract GG run and replay every green breakout from minutes."""
import numpy as np

import analyze_gg_vwap as gg
from analyze_rtl_every_red import verify
from analyze_rtl_vwap_cross import parse_report
from audit_granularity_ledgers import digest, reconcile_totals
from run_gg_every_green import RUN, TAG

CONTROL = gg.SPEC["tag"]


def baseline():
    """The frozen one-position NQ M30 GG control (all windows, no run cap)."""
    report = gg.cx.YM_RUNS / (CONTROL + ".htm")
    stats = gg.cx.YM_RUNS / f"runband_{CONTROL}_1.00_stats.csv"
    for path in (report, stats):
        assert digest(path) == gg.FROZEN[path]
    trades = parse_report(report, gg.SPEC["symbol"])
    reconcile_totals(trades, stats, CONTROL)
    np.testing.assert_array_equal(trades.requested_price, trades.fill_price)
    assert trades.ticket.is_unique and trades.entry_time.is_monotonic_increasing
    return trades


def main():
    verify(RUN, TAG, baseline(), green=True)


if __name__ == "__main__":
    main()
