"""Replay the NinjaScript offline and compare both legs with the paired MT5 exports.

Run on Windows with the local history and ledgers described in
docs/baseline/rtl-gg-continuation/MT5.md. All build and replay outputs are temporary.
"""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import replay_quotes
from project_paths import PROJECT_ROOT
from verify_rtl_gg_independent import LEGS, ledger

CSC = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")
NT8 = PROJECT_ROOT / "nt8"
# MT5 joint equity, including $0.51 per side, for each independent run.
RUNS = (("early", 20160101, 20200101, 1936.30, 4708.66),
        ("recent", 20200101, 20261205, 59628.04, 7002.39))


def write_history(path, bars, quotes, start, end):
    """Include the prior session to seed the first completed M30 candle."""
    dates = bars["date"]
    first, stop = dates.searchsorted([start, end])
    if first == stop:
        raise ValueError(f"No history for [{start}, {end})")
    if first:
        first = dates.searchsorted(dates[first - 1])
    rows = np.empty(stop - first, dtype=[("minute", "<i4"), ("quotes", "<f8", 4)])
    rows["minute"] = bars["day"][first:stop] * 1440 + bars["minute"][first:stop]
    rows["quotes"] = quotes[first:stop]
    rows.tofile(path)


def check_trades(tag, actual, expected):
    """Orders on different legs may close in either order on the same quote."""
    np.testing.assert_array_equal(actual.columns, expected.columns, err_msg=tag)
    for frame in (expected, actual):
        if set(frame.strategy) != set(LEGS):
            raise AssertionError(f"{tag}: unexpected strategy labels {frame.strategy.unique()}")
    times = ["submitted", "entry_time", "exit_time"]
    for leg in LEGS:
        reference = expected.loc[expected.strategy.eq(leg)].reset_index(drop=True)
        result = actual.loc[actual.strategy.eq(leg)].reset_index(drop=True)
        # MT5 sometimes stamps the first quote at :01 instead of :00.
        for frame in (reference, result):
            frame[times] = frame[times] // 60
        pd.testing.assert_frame_equal(result, reference, check_dtype=False, rtol=0, atol=1e-8,
                                      obj=f"{tag} {leg}")
        print(f"{tag} {leg}: {len(result):,} trades matched")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke-only", action="store_true", help="Run synthetic order tests without history")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        exe = work / "Replay.exe"
        subprocess.run([CSC, "/nologo", "/r:System.ComponentModel.DataAnnotations.dll",
                        f"/out:{exe}", "/optimize+", NT8 / "RTL_GG_Independent.cs",
                        NT8 / "tests/Replay.cs"], check=True, cwd=work)
        subprocess.run([exe], check=True, cwd=work)
        if args.smoke_only:
            return
        cache = study.CACHE if study.CACHE.exists() else None
        bars = engine.load_minutes(cache, study.SOURCE)
        quotes = replay_quotes(bars).reshape(-1, 4)
        history = work / "minutes.bin"
        for tag, start, end, net, dd in RUNS:
            write_history(history, bars, quotes, start, end)
            output = work / f"{tag}.tsv"
            replay = subprocess.run([exe, history, str(start), output, engine.CALENDAR], check=True,
                                    cwd=work, stdout=subprocess.PIPE, text=True)
            expected = ledger(tag)
            check_trades(tag, pd.read_csv(output, sep="\t"), expected)
            line = replay.stdout.strip().splitlines()[-1]
            label, profit, drawdown = line.split()
            if label != "EQUITY":
                raise ValueError(f"Unexpected replay output: {line}")
            np.testing.assert_allclose([expected.net.sum(), float(profit), float(drawdown)],
                                       [net, net, dd], rtol=0, atol=1e-6, err_msg=tag)
            print(f"{tag}: net ${net:,.2f}, maximum equity drawdown ${dd:,.2f} matched")


if __name__ == "__main__":
    main()
