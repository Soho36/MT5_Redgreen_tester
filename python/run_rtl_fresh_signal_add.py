"""Build and execute a native same-account RTL fresh-signal add study."""
import json
import shutil

from prepare_rtl_regression_slope import BASE, CONTROL, ROOT, replace, sha
from run_mt5_job import main as run_native

RUN = ROOT / "Reports/rtl_fresh_signal_add_20261126"
EXPERT = "RTL_fresh_signal_add"
TAG = "rtl_fresh_20261126"


def main():
    RUN.mkdir(exist_ok=True)
    assert not (RUN / (TAG + ".completed.json")).exists()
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
    (RUN / (EXPERT + ".mq5")).write_text(source, encoding="utf-8-sig")
    shutil.copyfile(ROOT / "mt5/experts/rtl_fresh_signal_add.mqh", RUN / "rtl_fresh_signal_add.mqh")
    shutil.copyfile(BASE / "early_closes.mqh", RUN / "early_closes.mqh")
    ini = (BASE / (CONTROL + ".ini")).read_text(encoding="utf-16")
    (RUN / (TAG + ".ini")).write_text(ini.replace("RTL_midpoint.ex5", EXPERT + ".ex5").replace(CONTROL, TAG),
                                      encoding="utf-16")
    job = dict(tag=TAG, outputs=[TAG+"_deals.tsv", TAG+"_check.tsv",
                                f"runband_{TAG}_1.00.csv", f"runband_{TAG}_1.00_stats.csv"])
    (RUN / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=[job]), indent=2))
    run_native(RUN, EXPERT)


if __name__ == "__main__":
    main()
