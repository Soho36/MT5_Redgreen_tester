"""Build and execute a native same-account RTL fresh-signal add study."""
import json
import shutil
import argparse

from prepare_rtl_regression_slope import BASE, CONTROL, ROOT, replace, sha
from run_mt5_job import main as run_native

RUN = ROOT / "Reports/rtl_fresh_signal_add_20261126"
EXPERT = "RTL_fresh_signal_add"
TAG = "rtl_fresh_20261126"
EVERY_RED_RUN = ROOT / "Reports/rtl_every_red_add_20261126"
EVERY_RED_TAG = "rtl_every_red_20261126"


def main(every_red=False):
    run, tag = (EVERY_RED_RUN, EVERY_RED_TAG) if every_red else (RUN, TAG)
    run.mkdir(exist_ok=True)
    assert not (run / (tag + ".completed.json")).exists()
    path = BASE / "RTL_midpoint.mq5"
    assert sha(path) == "b4b1879c5cd807ecb447510a2f6db7cf3417c41861b43e5ee6c792185062fa32"
    source = path.read_text(encoding="utf-8")
    source = replace(source, "int OnInit()\n{", '''#include "rtl_fresh_signal_add.mqh"
int OnInit()
{
   if(AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING ||
      _Period!=PERIOD_M30 || RiskReward!=1 || Lots!=1 || UseMidpoint) return INIT_FAILED;
   freshTrade.SetTypeFilling(ORDER_FILLING_RETURN);
   freshTrade.SetDeviationInPoints(0);''')
    source = replace(source, "   // ---- TRACK FLOATING", "   MaintainFreshStops();\n   // ---- TRACK FLOATING")
    source = replace(source, "void CloseAllPositions()\n{", "void CloseAllPositions()\n{\n   RemoveFreshOrders();")
    source = replace(source, "if(barClose >= target)\n   {", "if(barClose >= target)\n   {\n      RemoveFreshOrders();")
    source = replace(source, 'Print("⏳ Waiting fixed R:R → target=", target);', "CheckFreshSignal();")
    source = replace(source, "double OnTester()\n{", "double OnTester()\n{\n   ExportFreshDeals();")
    (run / (EXPERT + ".mq5")).write_text(source, encoding="utf-8-sig")
    shutil.copyfile(ROOT / "mt5/experts/rtl_fresh_signal_add.mqh", run / "rtl_fresh_signal_add.mqh")
    shutil.copyfile(BASE / "early_closes.mqh", run / "early_closes.mqh")
    ini = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    ini = replace(ini, "[TesterInputs]", "[TesterInputs]\nRequireFreshGeometry="+str(not every_red).lower())
    (run / (tag + ".ini")).write_text(ini.replace("RTL_midpoint.ex5", EXPERT + ".ex5").replace(CONTROL, tag),
                                       encoding="utf-16")
    job = dict(tag=tag, outputs=[tag+"_deals.tsv", tag+"_check.tsv",
                                f"runband_{tag}_1.00.csv", f"runband_{tag}_1.00_stats.csv"])
    (run / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=[job]), indent=2))
    run_native(run, EXPERT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--every-red", action="store_true")
    main(parser.parse_args().every_red)
