"""Run the independent-contract RTL tester on the same data as the single-position control."""
import json
import shutil

from prepare_rtl_regression_slope import ROOT, BASE, CONTROL, replace
from run_mt5_job import main as run_native

TAG = "rtl_every_red_independent_20261126"
EXPERT = "RTL_every_red"
RUN = ROOT / "Reports" / TAG


def main():
    RUN.mkdir(exist_ok=True)
    assert not (RUN / (TAG+".completed.json")).exists()
    shutil.copyfile(ROOT / "mt5/experts" / (EXPERT+".mq5"), RUN / (EXPERT+".mq5"))
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    tester, settings = (BASE / (CONTROL+".ini")).read_text(encoding="utf-16").split("[TesterInputs]")
    tester = replace(tester, "ToDate=2026.10.15", "ToDate=2026.10.01")
    tester = tester.replace("RTL_midpoint.ex5", EXPERT+".ex5").replace(CONTROL, TAG)
    config = tester+"[TesterInputs]\nRunTag="+TAG+"\n[Experts]"+settings.split("[Experts]")[1]
    (RUN / (TAG+".ini")).write_text(config, encoding="utf-16")
    job = dict(tag=TAG, outputs=[TAG+"_deals.tsv", TAG+"_stats.tsv"])
    (RUN/"manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=[job]), indent=2))
    run_native(RUN, EXPERT)


if __name__ == "__main__":
    main()
