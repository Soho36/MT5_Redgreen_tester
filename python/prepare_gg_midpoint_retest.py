"""Prepare the two GG midpoint retest exit rules on the archived NQ custom symbol."""
import json
import shutil

from mt5_expert_layout import tester_expert_path
from prepare_ym_baselines import STUDY as BASE
from project_paths import PROJECT_ROOT as ROOT

RUN = ROOT / "Reports/gg_midpoint_retest_20261208"
EXPERT = "GG_midpoint_retest"
CONTROL = "ymbase_20261023_gg_nq"
TAGS = {mode: f"gg_midretest_20261208_{mode}" for mode in ("fixed", "close")}


def prepare():
    RUN.mkdir(exist_ok=True)
    if any(RUN.glob("*.completed.json")):
        raise RuntimeError("Run already completed")
    shutil.copyfile(ROOT / "mt5/experts" / (EXPERT + ".mq5"), RUN / (EXPERT + ".mq5"))
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    template = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    tester, inputs = template.split("[TesterInputs]")
    restrictions = inputs.split("[Experts]")[1]
    jobs = []
    for mode, tag in TAGS.items():
        ini = tester.replace(CONTROL, tag).replace(tester_expert_path("GG_runband"), tester_expert_path(EXPERT))
        assert tester_expert_path(EXPERT) in ini
        fixed = str(mode == "fixed").lower()
        ini += f"[TesterInputs]\nRunTag={tag}\nRestingTarget={fixed}\n[Experts]" + restrictions
        (RUN / (tag + ".ini")).write_text(ini, encoding="utf-16")
        jobs.append(dict(tag=tag, outputs=[tag + suffix for suffix in ("_orders.csv", "_stats.csv")]))
    (RUN / "manifest.json").write_text(json.dumps(dict(jobs=jobs), indent=2))


if __name__ == "__main__":
    prepare()
