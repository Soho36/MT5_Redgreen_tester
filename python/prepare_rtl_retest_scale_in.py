"""Prepare native scale-in runs using the existing RTL netting-basket accounting."""
import json
import shutil

from prepare_averaging_study import HOOKS, build_source, replace_once
from prepare_rtl_regression_slope import BASE, CONTROL, ROOT

RUN = ROOT / "Reports/rtl_retest_scale_in_20261126"
EXPERT = "RTL_retest_scale_in"
ARMS = {"close": False, "wick_veto": True}


def tag(arm):
    return "rtl_scale_20261126_" + arm


def main():
    RUN.mkdir(exist_ok=True)
    assert not list(RUN.glob("*.completed.json"))
    code = build_source()
    code = replace_once(code, '"averaging_research.mqh"', '"scale_basket.mqh"\n#include "rtl_retest_scale_in.mqh"')
    code = replace_once(code, "if(isInPosition) PlaceAveragingOrder();\n   else CancelAveragingOrder();",
                        "if(!isInPosition) CancelAveragingOrder();")
    code = replace_once(code, 'Print("⏳ Waiting fixed R:R → target=", target);',
                        "TryRetestAdd(iTime(_Symbol,_Period,0));")
    code = replace_once(code, "AverageNearStopR<0 || AverageNearStopR>=1 || ", "_Period!=PERIOD_M30 || ")
    start = code.index("   if(AverageTarget)")
    code = code[:start] + code[code.index("   if(barClose >= target)", start):]
    code = replace_once(code, '"average_near_stop_r", "average_target",', '"veto_target_touch",')
    code = replace_once(code, "AverageNearStopR, (int)AverageTarget,", "(int)VetoTargetTouch,")
    code = replace_once(code, "Averaging variant requires tester, netting, 0<=fraction<1, no trailing/snapshot",
                        "Retest scale-in requires M30 tester, netting and no trailing/snapshot")
    (RUN / (EXPERT + ".mq5")).write_text(code, encoding="utf-8-sig")

    hooks = HOOKS.read_text(encoding="utf-8")
    hooks = "input bool VetoTargetTouch = false;\n" + hooks[hooks.index("ulong g_addTicket"):]
    start = hooks.index("void PlaceAveragingOrder()")
    send = hooks.index("   MqlTradeRequest req", start)
    hooks = hooks[:start] + "void SubmitRetestLimit(double stop)\n{\n" + hooks[send:]
    hooks = replace_once(hooks, '"near_stop_add"', '"retest_add"')
    (RUN / "scale_basket.mqh").write_text(hooks, encoding="utf-8")
    shutil.copyfile(HOOKS.with_name("rtl_retest_scale_in.mqh"), RUN / "rtl_retest_scale_in.mqh")
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")

    ini = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    jobs = []
    for arm, veto in ARMS.items():
        name = tag(arm)
        config = ini.replace("RTL_midpoint.ex5", EXPERT + ".ex5").replace(CONTROL, name)
        config = replace_once(config, "UseMidpoint=false", "VetoTargetTouch=" + str(veto).lower())
        (RUN / (name + ".ini")).write_text(config, encoding="utf-16")
        jobs.append(dict(tag=name, outputs=[f"runband_{name}_1.00.csv", f"runband_{name}_1.00_stats.csv"]))
    (RUN / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=jobs), indent=2))


if __name__ == "__main__":
    main()
