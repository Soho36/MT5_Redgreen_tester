"""Replay the baseline's timestamped position changes and trade the independent add in MT5."""
import json
import shutil

import numpy as np

from analyze_rtl_regression_slope import SYMBOL
from analyze_rtl_vwap_cross import parse_report
from audit_granularity_ledgers import reconcile_totals
from prepare_rtl_regression_slope import BASE, CONTROL, ROOT
from run_mt5_job import main as run_native

EXPERT = "RTL_reclaim_add"
TAG = "rtl_reclaim_add_20261126"
RUN = ROOT / "Reports" / TAG


def baseline():
    trades = parse_report(BASE / (CONTROL + ".htm"), SYMBOL)
    reconcile_totals(trades, BASE / f"runband_{CONTROL}_1.00_stats.csv", CONTROL)
    np.testing.assert_array_equal(trades.requested_price, trades.fill_price)
    assert trades.ticket.is_unique and trades.entry_time.is_monotonic_increasing
    assert trades.entry_time.iloc[1:].reset_index(drop=True).ge(trades.exit_time.iloc[:-1].reset_index(drop=True)).all()
    return trades


def main():
    RUN.mkdir(exist_ok=True)
    if (RUN / (TAG + ".completed.json")).exists():
        raise FileExistsError("Completed MT5 run already exists")
    trades = baseline()
    tape = trades[["ticket", "entry_time", "exit_time", "requested_price", "original_sl"]].copy()
    for col in ("entry_time", "exit_time"):
        tape[col] = tape[col].to_numpy("datetime64[s]").astype("int64")
    datafile = TAG + "_parents.tsv"
    tape.to_csv(RUN / datafile, index=False, header=False, sep="\t")
    shutil.copyfile(ROOT / "mt5/experts" / (EXPERT + ".mq5"), RUN / (EXPERT + ".mq5"))
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    template = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    tester, inputs = template.split("[TesterInputs]")
    tester = tester.replace("RTL_midpoint.ex5", EXPERT + ".ex5").replace(CONTROL, TAG)
    config = tester + "[TesterInputs]\nRunTag=" + TAG + "\n[Experts]" + inputs.split("[Experts]")[1]
    (RUN / (TAG + ".ini")).write_text(config, encoding="utf-16")
    job = dict(tag=TAG, inputs_files=[datafile], outputs=[TAG + "_decisions.tsv", TAG + "_stats.tsv"])
    (RUN / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=[job]), indent=2))
    run_native(RUN, EXPERT)


if __name__ == "__main__":
    main()
