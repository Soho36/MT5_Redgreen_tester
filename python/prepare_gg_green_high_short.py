"""Prepare two historical GG green-high short runs using the frozen fixed-target sell-limit EA."""
import json
import shutil

from prepare_rtl_regression_slope import replace, sha
from rtl_sell_limit_fade import ROOT, RUN as FADE_RUN, EXPERT as FADE_EXPERT

RUN = ROOT / "Reports/gg_green_high_sell_limit_20261125"
EXPERT = "GG_green_high_regression_short"
PREFIX = "ggshort7_20261125_"
ARMS = ("all", "down")

GATE = """
input bool RequireFallingSlope = true;
int slopeLog = INVALID_HANDLE;

bool AllowsGreenSignal(datetime barOpen)
{
   double closes[7];
   int count = CopyClose(_Symbol, PERIOD_M30, 1, 7, closes);
   // CopyClose places the oldest price first. OLS slope = numerator / 28.
   double numerator = 0;
   if(count == 7)
      for(int i = 0; i < 7; i++)
         numerator += (i - 3) * closes[i];
   bool allowed = !RequireFallingSlope || (count == 7 && numerator < 0);
   FileWrite(slopeLog, (long)barOpen, (long)iTime(_Symbol, PERIOD_M30, 1), count, numerator, (int)allowed);
   return allowed;
}

void OnDeinit(const int reason)
{
   if(slopeLog != INVALID_HANDLE) FileClose(slopeLog);
}
"""


def main():
    RUN.mkdir(parents=True, exist_ok=True)
    assert not list(RUN.glob("*.completed.json"))
    src = FADE_RUN / (FADE_EXPERT + ".mq5")
    assert sha(src) == "578aed32defb429ec1a3277ce96cba98d671d85dcd8c62e3b4ab5f2b8d462711"
    code = src.read_text(encoding="utf-8")
    code = code[code.index("#property strict"):]
    code = "// GG green candle high, short limit, fixed target. Historical tester only.\n" + code
    code = replace(code, "if(c1 >= o1) return;   // green or doji: leave the resting order alone",
                   "if(c1 <= o1) return;   // Red or doji: keep any existing limit.")
    code = replace(code, "double range = h1 - l1;", "if(!AllowsGreenSignal(barOpen)) return;\n   double range = h1 - l1;")
    code = replace(code, "int OnInit()", GATE + "\nint OnInit()")
    code = replace(code, "   g_csvName =", """   slopeLog = FileOpen("slope_" + g_runTag + ".tsv", FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON, '\\t');
   if(slopeLog == INVALID_HANDLE) return INIT_FAILED;
   FileWrite(slopeLog, "bar", "signal", "count", "numerator", "allowed");
   g_csvName =""")
    code = replace(code, "input EXIT_MODE ExitMode = EXIT_BAR_CLOSE;", "input EXIT_MODE ExitMode = EXIT_RESTING_TP;")
    code = code.replace("red candle", "green candle").replace("red high", "green high").replace("red low", "green low")
    code = code.replace(FADE_EXPERT, EXPERT).replace("RTL mirrored sell limit:", "GG green high sell limit:")
    include = "gg_green_high_early_closes.mqh"
    code = replace(code, '"early_closes.mqh"', '"' + include + '"')
    (RUN / (EXPERT + ".mq5")).write_text(code, encoding="utf-8")
    shutil.copyfile(FADE_RUN / "early_closes.mqh", RUN / include)
    ini = (FADE_RUN / "selllimit_20261116_tp.ini").read_text(encoding="utf-16")
    assert {"RiskReward=1.0", "EntryOffsetTicks=0", "ExitMode=1", "AllowOrderAtMarket=false", "Period=M30"} <= set(ini.splitlines())
    jobs = []
    for arm in ARMS:
        tag = PREFIX + arm
        config = ini.replace("selllimit_20261116_tp", tag).replace(FADE_EXPERT + ".ex5", EXPERT + ".ex5")
        config = replace(config, "[TesterInputs]", "[TesterInputs]\nRequireFallingSlope=" + str(arm == "down").lower())
        (RUN / (tag + ".ini")).write_text(config, encoding="utf-16")
        jobs.append(dict(tag=tag, outputs=[f"sell_limit_{tag}_1.00.csv", f"sell_limit_{tag}_1.00_stats.csv", f"slope_{tag}.tsv"]))
    (RUN / "manifest.json").write_text(json.dumps(dict(expert=EXPERT, jobs=jobs), indent=2))


if __name__ == "__main__":
    main()
