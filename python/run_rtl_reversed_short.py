"""Compile and backtest the short-only RTL expert on its reference MNQ symbol."""
import json
import shutil

from analyze_rtl_vwap_cross import INSTRUMENTS, run_paths
from project_paths import PROJECT_ROOT
from run_mt5_job import main as run_native

EXPERT = "RTL_reversed_short"
TAG = "rtl_reversed_short_20261209"
RUN = PROJECT_ROOT / "Reports" / TAG


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    if (RUN / (TAG + ".completed.json")).exists():
        raise FileExistsError("Native run already completed")
    for filename in (EXPERT + ".mq5", "early_closes.mqh"):
        shutil.copyfile(PROJECT_ROOT / "mt5/experts" / filename, RUN / filename)
    spec = INSTRUMENTS["NQ"]
    original = run_paths(spec)["ini"].read_text(encoding="utf-16")
    tester, inputs = original.split("[TesterInputs]")
    tester = tester.replace("CodexBaselineResearch\\RTL_runband.ex5", "CodexResearch\\" + EXPERT + ".ex5")
    tester = tester.replace("ToDate=2026.10.23", "ToDate=2026.10.01").replace(spec["tag"] + ".htm", TAG + ".htm")
    assert EXPERT + ".ex5" in tester and "ToDate=2026.10.01" in tester and TAG + ".htm" in tester
    config = tester + "[TesterInputs]\nLots=1.0\nRiskReward=1.0\nRunTag=" + TAG + "\n[Experts]" + inputs.split("[Experts]")[1]
    (RUN / (TAG + ".ini")).write_text(config, encoding="utf-16")
    (RUN / "manifest.json").write_text(json.dumps({"jobs": [{"tag": TAG, "outputs": [TAG + "_deals.tsv"]}]}))
    run_native(RUN, EXPERT)


if __name__ == "__main__":
    main()
