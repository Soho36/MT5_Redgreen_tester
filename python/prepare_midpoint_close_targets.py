"""Prepare GG and RTL midpoint entries with both M30-close target references."""
import json
import shutil

from mt5_expert_layout import tester_expert_path
from prepare_gg_midpoint_retest import BASE, CONTROL, EXPERT as ORIGINAL, ROOT

RUN = ROOT / "Reports/midpoint_close_targets_20261208"
EXPERT = "Midpoint_close_targets"
ARMS = {(strategy, target): f"midclose_20261208_{strategy}_{target}"
        for strategy in ("gg", "rtl") for target in ("midpoint", "high")}


def prepare():
    RUN.mkdir(exist_ok=True)
    if any(RUN.glob("*.completed.json")):
        raise RuntimeError("Preserve completed runs")
    source = (ROOT / "mt5/experts" / (ORIGINAL + ".mq5")).read_text(encoding="utf-8")
    replacements = {
        "input bool RestingTarget = true;":
            "input bool GreenSignal = true;\ninput bool TargetFromHigh = false;\ndouble activeTarget;",
        "if(prev[0].close>prev[0].open)":
            "if(GreenSignal ? prev[0].close>prev[0].open : prev[0].close<prev[0].open)",
        "double target = entry+(entry-signalLow);":
            "double reference = TargetFromHigh ? signalHigh : entry;\n   double target = 2*reference-signalLow;",
        "RestingTarget ? target : 0": "0",
        "      placed++;": "      activeTarget = target;\n      placed++;",
        """         double entry = PositionGetDouble(POSITION_PRICE_OPEN);
         double risk = entry-PositionGetDouble(POSITION_SL);
         if(!RestingTarget && prev[0].close>=entry+risk) Ok(trade.PositionClose(_Symbol));""":
            """         // A limit may fill on this bar's opening quote, after the previous close.
         datetime fillTime = (datetime)PositionGetInteger(POSITION_TIME);
         if(fillTime < bar && prev[0].close>=activeTarget) Ok(trade.PositionClose(_Symbol));""",
    }
    for old, new in replacements.items():
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    assert "RestingTarget" not in source
    (RUN / (EXPERT + ".mq5")).write_text(source, encoding="utf-8")
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    template = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    tester, inputs = template.split("[TesterInputs]")
    restrictions = inputs.split("[Experts]")[1]
    jobs = []
    for (strategy, target), tag in ARMS.items():
        ini = tester.replace(CONTROL, tag).replace(tester_expert_path("GG_runband"), tester_expert_path(EXPERT))
        assert tester_expert_path(EXPERT) in ini
        ini += f"[TesterInputs]\nRunTag={tag}\nGreenSignal={str(strategy == 'gg').lower()}\n"
        ini += f"TargetFromHigh={str(target == 'high').lower()}\n[Experts]" + restrictions
        (RUN / (tag + ".ini")).write_text(ini, encoding="utf-16")
        jobs.append(dict(tag=tag, outputs=[tag + suffix for suffix in ("_orders.csv", "_stats.csv")]))
    (RUN / "manifest.json").write_text(json.dumps(dict(jobs=jobs), indent=2))


if __name__ == "__main__":
    prepare()
