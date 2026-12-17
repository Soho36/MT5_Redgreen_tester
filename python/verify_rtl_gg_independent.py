"""Verify the paired RTL/GG tester against the original trade lists and MT5 deals.

Run after the tests described in docs/baseline/rtl-gg-continuation/MT5.md.
Uses the local reports only. This never launches the terminal.
"""
import re

import numpy as np
import pandas as pd

import compare_small_targets as study
from project_paths import PROJECT_ROOT

RUN = PROJECT_ROOT / "Reports/rtl_gg_independent_20261213"
PREFIX = "rtl_gg_pair_20261213_"
LEGS = {"RTL": 0.1, "GG": 1.0}
CELL = re.compile(r"<td\b[^>]*>(.*?)</td>", re.I)


def ledger(tag):
    return pd.read_csv(RUN / f"{PREFIX}{tag}_trades.tsv", sep="\t")


def check_leg(trades, name, period):
    """Match the first quote of each minute even if the tester labels it :01."""
    rr = LEGS[name]
    times = ["submitted", "entry_time", "exit_time"]
    original = pd.read_csv(study.RUN / f"trades_{name.lower()}_{rr:.1f}.csv",
                           parse_dates=["session", *times])
    ref = study.period(original, period).reset_index(drop=True)
    actual = trades.loc[trades.strategy.eq(name)].reset_index(drop=True)
    assert len(actual) == len(ref) and actual.lots.eq(1).all()
    for col in times:
        stamp = pd.to_datetime(actual[col], unit="s")
        np.testing.assert_array_equal(stamp.dt.floor("min"), ref[col].dt.floor("min"), err_msg=col)
    for col in ("fill", "sl", "exit_price", "reason", "gross"):
        np.testing.assert_array_equal(actual[col], ref[col], err_msg=col)
    np.testing.assert_allclose(actual.target, ref.fill + rr * (ref.fill - ref.sl), atol=1e-8, rtol=0)
    np.testing.assert_allclose(actual.net, ref.gross - 1.02, atol=1e-8, rtol=0)
    if period == study.MAIN[-1]:
        pd.testing.assert_frame_equal(actual, ledger(name.lower() + "_only"), check_exact=True)
    print(f"{period} {name} matched {len(actual):,} trades including exits and initial stops")


def check_report(tag, trades, expected_dd, *, path=None):
    """Check all fills against the report and reconcile P&L each time the account is flat."""
    if path is None:
        path = RUN / f"{PREFIX}{tag}.htm"
    with path.open(encoding="utf-16") as report:
        header = report.read(44000)
        match = re.search(r"OnTester result:</td>\s*<td[^>]*><b>([^<]+)", header)
        assert match, path
        ratio = float(match[1])
        np.testing.assert_allclose(ratio, trades.net.sum() / expected_dd, rtol=0, atol=1e-9)
        report.seek(0)
        for line in report:
            if ">Deals<" in line:
                break
        deals = []
        for line in report:
            if "<tr" not in line or "</tr>" not in line:
                continue
            cells = CELL.findall(line)
            if len(cells) != 13 or cells[3] not in ("buy", "sell"):
                continue
            assert float(cells[5]) == 1
            deals.append((int(cells[1]), cells[3], cells[0], float(cells[6].replace(" ", "")),
                          float(cells[10].replace(" ", ""))))

    # HTML deal rows can be out of order. Deal IDs preserve actual execution order.
    df = pd.DataFrame(sorted(deals), columns=["deal", "side", "time", "price", "pnl"])
    assert df.deal.is_unique and len(df) == 2 * len(trades)
    df["time"] = pd.to_datetime(df.time, format="%Y.%m.%d %H:%M:%S").astype("datetime64[s]").astype("int64")
    for side, stamp, price in (("buy", "entry_time", "fill"), ("sell", "exit_time", "exit_price")):
        actual = df.loc[df.side.eq(side), ["time", "price"]].sort_values(["time", "price"])
        expected = trades[[stamp, price]].sort_values([stamp, price])
        np.testing.assert_array_equal(actual.to_numpy(), expected.to_numpy())

    signed = np.where(df.side.eq("buy"), 1, -1)
    held = signed.cumsum()
    assert held.min() == 0 and held.max() == 2 and held[-1] == 0
    cash = -signed * df.price * study.POINT
    np.testing.assert_allclose(cash.sum(), trades.gross.sum(), atol=1e-8, rtol=0)
    # MT5 averages overlapping entry prices. Bound the rounding difference per flat interval.
    drift = np.rint(100 * (df.pnl - cash)).astype(int).cumsum()[held == 0]
    assert np.abs(np.diff(np.r_[0, drift])).max() <= 1
    print(f"{tag}: {len(trades):,} exits, gross {cash.sum():.2f}, MT5 {df.pnl.sum():.2f}, "
          f"net {trades.net.sum():.2f}, DD {expected_dd:.2f}, OnTester {ratio:.4f}")


def main():
    for tag, period, dd in (("early", study.MAIN[0], 4708.66), ("recent", study.MAIN[1], 7002.39)):
        trades = ledger(tag)
        assert set(trades.strategy) == set(LEGS)
        for name in LEGS:
            check_leg(trades, name, period)
        check_report(tag, trades, dd)
    check_report("default", ledger("recent"), 7002.39)


if __name__ == "__main__":
    main()
