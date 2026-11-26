// M30 RTL with a close-confirmed buy limit. Historical Strategy Tester experiment.
#property strict
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input string RunTag = "rtl_retest_manual";
CTrade trade;
datetime lastBar, session, signalBar, breakBar;
double signalHigh, signalLow;
int placed, skippedOpen, failures;

int Cutoff(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar, d);
   int key = d.year*10000 + d.mon*100 + d.day;
   for(int i=0; i<EC_COUNT; i++)
      if(EC_DATE[i]==key) return EC_FLAT_MIN[i];
   return 23*60+30;
}

bool Succeeded(bool sent)
{
   uint code = trade.ResultRetcode();
   if(sent && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   failures++;
   Print("Trade request failed: ", trade.ResultRetcodeDescription());
   return false;
}

void ClearSetup()
{
   signalBar = 0;
   breakBar = 0;
   for(int i=OrdersTotal()-1; i>=0; i--)
   {
      ulong ticket = OrderGetTicket(i);
      if(ticket && OrderGetString(ORDER_SYMBOL)==_Symbol)
         Succeeded(trade.OrderDelete(ticket));
   }
}

void SubmitLimit()
{
   if(signalHigh >= SymbolInfoDouble(_Symbol,SYMBOL_ASK)) skippedOpen++;
   else if(Succeeded(trade.BuyLimit(1.0, signalHigh, _Symbol, signalLow, 0))) placed++;
   signalBar = 0;
   breakBar = 0;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30) return INIT_FAILED;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFilling(ORDER_FILLING_RETURN);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   datetime bar = iTime(_Symbol,_Period,0);
   if(bar==lastBar) return;
   lastBar = bar;
   datetime date = bar-bar%86400;
   int minute = (int)((bar-date)/60);
   bool afterCutoff = minute>=Cutoff(bar);
   if((session!=0 && date!=session) || afterCutoff)
   {
      ClearSetup();
      if(PositionSelect(_Symbol)) Succeeded(trade.PositionClose(_Symbol));
   }
   session = date;
   if(afterCutoff) return;

   MqlRates prev[1];
   if(CopyRates(_Symbol,_Period,1,1,prev)!=1) return;
   if(PositionSelect(_Symbol))
   {
      double entry = PositionGetDouble(POSITION_PRICE_OPEN);
      double risk = entry-PositionGetDouble(POSITION_SL);
      if(prev[0].close>=entry+risk) Succeeded(trade.PositionClose(_Symbol));
      return;
   }
   if(minute<60) { ClearSetup(); return; }

   if(signalBar!=0)
   {
      if(breakBar!=0)
      {
         if(prev[0].time==breakBar+1800 && bar==prev[0].time+1800 && prev[0].close>signalHigh)
         {
            SubmitLimit();
            return;
         }
         signalBar = 0;
         breakBar = 0;
      }
      else if(prev[0].high>signalHigh)
      {
         if(bar==prev[0].time+1800)
         {
            breakBar = prev[0].time;
            return;
         }
         signalBar = 0;
      }
   }
   if(prev[0].close<prev[0].open)
   {
      ClearSetup();
      signalBar = prev[0].time;
      signalHigh = prev[0].high;
      signalLow = prev[0].low;
   }
}

double OnTester()
{
   int f = FileOpen(RunTag+"_stats.csv",FILE_WRITE|FILE_CSV|FILE_COMMON);
   if(f!=INVALID_HANDLE)
   {
      FileWrite(f,"trades","gross","placed","skipped_open","failures");
      FileWrite(f,(int)TesterStatistics(STAT_TRADES),TesterStatistics(STAT_PROFIT),
                placed,skippedOpen,failures);
      FileClose(f);
   }
   return TesterStatistics(STAT_PROFIT);
}
