"""Compile the M30 third-leg tester and run the 1R and 1.5R reference jobs."""
import json
import shutil

from project_paths import PROJECT_ROOT
from run_mt5_job import main as run_native
from run_rtl_reversed_short import EXPERT as SHORT_EXPERT, RUN as SHORT_RUN, TAG as SHORT_TAG

EXPERT = "RTL_third_leg"
RUN = PROJECT_ROOT / "Reports/rtl_third_leg_native_20261209"
JOBS = {"rtl_third_20261209_15r": 1.5, "rtl_third_20261209_1r": 1.0}


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    if all((RUN / (tag + ".completed.json")).exists() for tag in JOBS):
        raise FileExistsError("Native validation runs already completed")
    for name in (EXPERT + ".mq5", "early_closes.mqh"):
        shutil.copyfile(PROJECT_ROOT / "mt5/experts" / name, RUN / name)
    config = (SHORT_RUN / (SHORT_TAG + ".ini")).read_text(encoding="utf-16")
    tester, inputs = config.split("[TesterInputs]")
    jobs = []
    for tag, ratio in JOBS.items():
        header = tester.replace(SHORT_EXPERT + ".ex5", EXPERT + ".ex5").replace(SHORT_TAG + ".htm", tag + ".htm")
        assert EXPERT + ".ex5" in header and tag + ".htm" in header
        ini = header + f"[TesterInputs]\nLots=1.0\nRiskReward={ratio}\nRunTag={tag}\n[Experts]" + inputs.split("[Experts]")[1]
        (RUN / (tag + ".ini")).write_text(ini, encoding="utf-16")
        jobs.append(dict(tag=tag, outputs=[tag + "_deals.tsv"]))
    (RUN / "manifest.json").write_text(json.dumps({"jobs": jobs}))
    run_native(RUN, EXPERT)


if __name__ == "__main__":
    main()
