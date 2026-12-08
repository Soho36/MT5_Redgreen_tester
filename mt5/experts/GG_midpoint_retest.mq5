// Research on the ungated M30 GG setup, using session-clock custom symbol history.
#property strict
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input string RunTag = "gg_midpoint_retest";
input bool RestingTarget = true;
CTrade trade;
datetime lastBar, session, signalBar;
double signalHigh, signalLow, tickSize;
int signals, placed, failures, audit;

int Cutoff(datetime date)
{
   MqlDateTime d;
   TimeToStruct(date, d);
   int key = d.year*10000 + d.mon*100 + d.day;
   for(int i=0; i<EC_COUNT; i++)
      if(EC_DATE[i]==key) return EC_FLAT_MIN[i];
   return 23*60+30;
}

bool Ok(bool sent)
{
   uint code = trade.ResultRetcode();
   if(sent && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   failures++;
   Print("Trade request failed ", trade.ResultRetcodeDescription());
   return false;
}

void CancelSetup()
{
   signalBar = 0;
   for(int i=OrdersTotal()-1; i>=0; i--)
   {
      ulong ticket = OrderGetTicket(i);
      if(ticket && OrderGetString(ORDER_SYMBOL)==_Symbol)
         Ok(trade.OrderDelete(ticket));
   }
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30) return INIT_FAILED;
   tickSize = SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   if(tickSize<=0) return INIT_FAILED;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFilling(ORDER_FILLING_RETURN);
   audit = FileOpen(RunTag+"_orders.csv",FILE_WRITE|FILE_CSV|FILE_COMMON);
   if(audit==INVALID_HANDLE) return INIT_FAILED;
   FileWrite(audit,"ticket","signal_bar","high","low","activated","bid","entry","threshold");
   return INIT_SUCCEEDED;
}

void OnTick()
{
   datetime bar = iTime(_Symbol,_Period,0);
   if(bar!=lastBar)
   {
      lastBar = bar;
      datetime date = bar-bar%86400;
      int minute = (int)((bar-date)/60);
      bool afterCutoff = minute>=Cutoff(date);
      if((session!=0 && date!=session) || afterCutoff)
      {
         CancelSetup();
         if(PositionSelect(_Symbol)) Ok(trade.PositionClose(_Symbol));
      }
      session = date;
      if(afterCutoff) return;

      MqlRates prev[1];
      if(CopyRates(_Symbol,_Period,1,1,prev)!=1) return;
      if(PositionSelect(_Symbol))
      {
         double entry = PositionGetDouble(POSITION_PRICE_OPEN);
         double risk = entry-PositionGetDouble(POSITION_SL);
         if(!RestingTarget && prev[0].close>=entry+risk) Ok(trade.PositionClose(_Symbol));
         return;
      }
      if(minute<60) { CancelSetup(); return; }
      if(prev[0].close>prev[0].open)
      {
         CancelSetup();
         signalBar = prev[0].time;
         signalHigh = prev[0].high;
         signalLow = prev[0].low;
         signals++;
      }
   }
   if(signalBar==0) return;
   MqlTick quote;
   if(!SymbolInfoTick(_Symbol,quote) || quote.bid<=signalHigh) return;
   double entry = MathRound((signalHigh+signalLow)/(2*tickSize))*tickSize;
   double target = entry+(entry-signalLow);
   if(Ok(trade.BuyLimit(1.0,entry,_Symbol,signalLow,RestingTarget ? target : 0)))
   {
      placed++;
      FileWrite(audit,trade.ResultOrder(),(long)signalBar,signalHigh,signalLow,
                (long)quote.time,quote.bid,entry,target);
   }
   signalBar = 0;
}

double OnTester()
{
   FileFlush(audit);
   int f=FileOpen(RunTag+"_stats.csv",FILE_WRITE|FILE_CSV|FILE_COMMON);
   if(f!=INVALID_HANDLE)
   {
      FileWrite(f,"signals","placed","failures","trades","gross");
      FileWrite(f,signals,placed,failures,(int)TesterStatistics(STAT_TRADES),TesterStatistics(STAT_PROFIT));
      FileClose(f);
   }
   return TesterStatistics(STAT_PROFIT);
}

void OnDeinit(const int reason)
{
   if(audit!=INVALID_HANDLE) FileClose(audit);
}
