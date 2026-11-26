"""Prepare the single native RTL breakout, confirmation, and retest experiment."""
import json
import shutil

from prepare_rtl_regression_slope import BASE, CONTROL, ROOT

RUN = ROOT / "Reports/rtl_confirmed_retest_20261126_final"
EXPERT = "RTL_confirmed_retest"
TAG = "rtl_retest_20261126"


def main():
    RUN.mkdir(exist_ok=True)
    assert not (RUN / (TAG + ".completed.json")).exists()
    shutil.copyfile(ROOT / "mt5/experts" / (EXPERT + ".mq5"), RUN / (EXPERT + ".mq5"))
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    original = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    tester, inputs = original.split("[TesterInputs]")
    tester = tester.replace("RTL_midpoint.ex5", EXPERT + ".ex5").replace(CONTROL, TAG)
    restrictions = inputs.split("[Experts]")[1]
    config = tester + "[TesterInputs]\nRunTag=" + TAG + "\n[Experts]" + restrictions
    (RUN / (TAG + ".ini")).write_text(config, encoding="utf-16")
    jobs = [dict(tag=TAG, outputs=[TAG + "_stats.csv"])]
    (RUN / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=jobs), indent=2))


if __name__ == "__main__":
    main()
