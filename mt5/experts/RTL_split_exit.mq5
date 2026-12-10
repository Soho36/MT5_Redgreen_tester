// One or two equal legs on an M30 RTL breakout. Times use the research symbol's session clock.
#property strict
#property description "Netting Strategy Tester, M30. Both targets use the last closed candle."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input double LotsPerLeg = 1.0;
input double FirstExitR = 0.1;
input bool EnableSecondLeg = true;
input double RunnerExitR = 1.0;
input bool MoveRunnerToBreakeven = false; // After first exit, protect the runner at its entry price
input double MaxSignalPoints = 200.0; // Price units (200.0 NQ points), zero disables cap
input string DealExport = ""; // Optional TSV filename in Common/Files

CTrade trade;
datetime lastBar, previousDate, flattenedDate;
ulong pending;
double entryVolume;
double initialStopAfterPartial;
bool failed;

void Fail(string message)
{
   failed=true;
   Print("RTL split exit: ", message);
   TesterStop();
}

bool Completed(bool sent)
{
   if(sent && (trade.ResultRetcode()==TRADE_RETCODE_DONE || trade.ResultRetcode()==TRADE_RETCODE_PLACED))
      return true;
   Fail(trade.ResultRetcodeDescription());
   return false;
}

bool CancelPending()
{
   if(pending && OrderSelect(pending) && !Completed(trade.OrderDelete(pending))) return false;
   pending=0;
   return true;
}

bool Flatten()
{
   if(!CancelPending()) return false;
   if(PositionSelect(_Symbol)) return Completed(trade.PositionClose(_Symbol));
   return true;
}

int Cutoff(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar,d);
   int date=d.year*10000+d.mon*100+d.day;
   for(int i=0;i<EC_COUNT;i++)
      if(EC_DATE[i]==date) return EC_FLAT_MIN[i];
   return 23*60+30;
}

void ManagePosition(double previousClose)
{
   double entry=PositionGetDouble(POSITION_PRICE_OPEN);
   double stop=PositionGetDouble(POSITION_SL);
   double volume=PositionGetDouble(POSITION_VOLUME);
   bool both=EnableSecondLeg && MathAbs(volume-entryVolume)<1e-8;
   double initialStop=(EnableSecondLeg && !both) ? initialStopAfterPartial : stop;
   if(PositionGetInteger(POSITION_TYPE)!=POSITION_TYPE_BUY || initialStop<=0 || initialStop>=entry ||
      stop<=0 || stop>entry ||
      (!both && MathAbs(volume-LotsPerLeg)>1e-8))
   {
      Fail("Unexpected position size, direction or stop.");
      return;
   }
   double risk=entry-initialStop;
   double finalExitR=EnableSecondLeg ? RunnerExitR : FirstExitR;
   if(previousClose>=entry+finalExitR*risk)
      Completed(trade.PositionClose(_Symbol));
   else if(both && previousClose>=entry+FirstExitR*risk)
   {
      // On a netting account an opposite market deal reduces the open long.
      if(!Completed(trade.Sell(LotsPerLeg,_Symbol,0,0,0,"First close target"))) return;
      initialStopAfterPartial=stop;
      if(!PositionSelect(_Symbol) || MathAbs(PositionGetDouble(POSITION_VOLUME)-LotsPerLeg)>1e-8)
      {
         Fail("First exit did not leave one leg.");
         return;
      }
      double runnerStop=MoveRunnerToBreakeven ? entry : stop;
      if(MoveRunnerToBreakeven && SymbolInfoDouble(_Symbol,SYMBOL_BID)<=entry)
         Completed(trade.PositionClose(_Symbol)); // The first executable quote already reached BE.
      else if(PositionGetDouble(POSITION_SL)!=runnerStop)
         Completed(trade.PositionModify(_Symbol,runnerStop,0));
   }
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30 ||
      AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
   {
      Print("Select a netting Strategy Tester account, M30 and session-clock history.");
      return INIT_FAILED;
   }
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   entryVolume=EnableSecondLeg ? 2*LotsPerLeg : LotsPerLeg;
   if(!MathIsValidNumber(FirstExitR) || FirstExitR<=0 ||
      (EnableSecondLeg && (!MathIsValidNumber(RunnerExitR) || RunnerExitR<FirstExitR)) ||
      !MathIsValidNumber(MaxSignalPoints) || MaxSignalPoints<0 ||
      !MathIsValidNumber(LotsPerLeg) || step<=0 || LotsPerLeg<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN) ||
      entryVolume>SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX) || MathAbs(LotsPerLeg/step-MathRound(LotsPerLeg/step))>1e-8)
      return INIT_PARAMETERS_INCORRECT;
   trade.SetDeviationInPoints(5);
   trade.SetTypeFillingBySymbol(_Symbol);
   trade.LogLevel(LOG_LEVEL_ERRORS);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   datetime bar=iTime(_Symbol,PERIOD_M30,0);
   if(failed || bar<=0 || bar==lastBar) return;
   lastBar=bar;
   datetime day=bar-bar%86400;
   int minute=(int)((bar-day)/60);
   if(previousDate && previousDate!=day && previousDate!=flattenedDate && !Flatten()) return;
   previousDate=day;
   if(minute>=Cutoff(bar))
   {
      if(flattenedDate!=day && Flatten()) flattenedDate=day;
      return;
   }
   MqlRates prev[1];
   if(CopyRates(_Symbol,PERIOD_M30,1,1,prev)!=1) return;
   if(PositionSelect(_Symbol))
   {
      ManagePosition(prev[0].close);
      return;
   }
   double width=prev[0].high-prev[0].low;
   if(minute<60 || width<_Point || (MaxSignalPoints>0 && width>MaxSignalPoints))
   {
      CancelPending();
      return;
   }
   if(prev[0].close>=prev[0].open || !CancelPending()) return;
   if(prev[0].high<=SymbolInfoDouble(_Symbol,SYMBOL_BID)) return;
   bool sent=trade.BuyStop(entryVolume,prev[0].high,_Symbol,prev[0].low);
   if(trade.ResultRetcode()==TRADE_RETCODE_INVALID_PRICE) return;
   if(Completed(sent)) pending=trade.ResultOrder();
}

double OnTester()
{
   if(failed) return -1;
   if(DealExport=="") return TesterStatistics(STAT_PROFIT);
   if(!HistorySelect(0,TimeCurrent())) return -1;
   int f=FileOpen(DealExport,FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(f==INVALID_HANDLE) { Print("Could not export deals: ",GetLastError()); return -1; }
   FileWrite(f,"position","time","side","volume","price","profit");
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol) continue;
      FileWrite(f,HistoryDealGetInteger(d,DEAL_POSITION_ID),HistoryDealGetInteger(d,DEAL_TIME),
                HistoryDealGetInteger(d,DEAL_TYPE),HistoryDealGetDouble(d,DEAL_VOLUME),
                HistoryDealGetDouble(d,DEAL_PRICE),HistoryDealGetDouble(d,DEAL_PROFIT));
   }
   FileClose(f);
   return TesterStatistics(STAT_PROFIT);
}
