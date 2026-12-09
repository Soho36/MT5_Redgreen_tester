// M30 tester EA: virtual long -> virtual short -> independently managed native long.
#property strict
#property description "Trade the original red candle's second breakout after both virtual stops."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input double Lots=1.0;           // Lots per third-leg long
input double RiskReward=1.0;     // Third-leg target (reward per unit of risk)
input string RunTag="rtl_third_leg";

enum ParentState { FLAT, ARMED, VIRTUAL_LONG };
ParentState parent=FLAT;
double parentHigh,parentLow;
datetime parentSignal;

// Each virtual short owns a native buy stop. Once filled, the same sequence
// owns a protective sell stop, even if other sequences are also long.
struct Sequence
{
   double high,low;
   ulong entry,stop,phaseTick;
};
Sequence sequences[];
CTrade trade;
ulong ticks;
datetime lastBar,previousDay,flattenedDay;
bool failed,visual;

void Fail(string why)
{
   Print("RTL third leg: ",why);
   failed=true;
   TesterStop();
}

bool Done(bool sent)
{
   uint code=trade.ResultRetcode();
   if(sent && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   Fail(trade.ResultRetcodeDescription());
   return false;
}

bool Filled(ulong ticket)
{
   if(HistoryOrderSelect(ticket) && HistoryOrderGetInteger(ticket,ORDER_STATE)==ORDER_STATE_FILLED)
      return true;
   Fail("Unexpected terminal state for order "+(string)ticket);
   return false;
}

int Cutoff(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar,d);
   int date=d.year*10000+d.mon*100+d.day;
   for(int i=0;i<EC_COUNT;i++)
      if(EC_DATE[i]==date) return EC_FLAT_MIN[i];
   return 1410;
}

void OnQuote(double bid)
{
   int longs=0;
   for(int i=ArraySize(sequences)-1;i>=0;i--)
   {
      ulong stop=sequences[i].stop;
      if(stop && !OrderSelect(stop))
      {
         if(!Filled(stop)) return;
         ArrayRemove(sequences,i,1);
         continue;
      }
      if(!stop && !OrderSelect(sequences[i].entry))
      {
         if(!Filled(sequences[i].entry)) return;
         if(!Done(trade.SellStop(Lots,sequences[i].low,_Symbol,0,0,ORDER_TIME_GTC,0,
                                 "s"+(string)sequences[i].entry))) return;
         sequences[i].stop=trade.ResultOrder();
         sequences[i].phaseTick=ticks;
      }
      if(sequences[i].stop) longs++;
   }
   bool positioned=PositionSelect(_Symbol);
   double volume=positioned?PositionGetDouble(POSITION_VOLUME):0;
   if((positioned && PositionGetInteger(POSITION_TYPE)!=POSITION_TYPE_BUY) || MathAbs(volume-longs*Lots)>1e-8)
   {
      Fail("Aggregate volume differs from open third-leg longs");
      return;
   }
   if(parent==ARMED && bid>=parentHigh) parent=VIRTUAL_LONG;
   else if(parent==VIRTUAL_LONG && bid<=parentLow)
   {
      if(!Done(trade.BuyStop(Lots,parentHigh,_Symbol,0,0,ORDER_TIME_GTC,0,"b"+(string)(long)parentSignal))) return;
      int n=ArraySize(sequences);
      ArrayResize(sequences,n+1);
      sequences[n].entry=trade.ResultOrder();
      sequences[n].stop=0;
      sequences[n].phaseTick=ticks;
      sequences[n].high=parentHigh;
      sequences[n].low=parentLow;
      parent=FLAT;
   }
}

void ExitSequences(bool flatten,double closedBid)
{
   for(int i=ArraySize(sequences)-1;i>=0;i--)
   {
      Sequence s=sequences[i];
      if(!flatten)
      {
         // The last tick of the closed candle must have followed this phase's entry.
         if(ticks<=s.phaseTick+1) continue;
         double risk=s.high-s.low;
         if(s.stop && closedBid<s.high+RiskReward*risk) continue;
         if(!s.stop && closedBid>s.low-risk) continue;
      }
      if(!Done(trade.OrderDelete(s.stop?s.stop:s.entry))) return;
      if(s.stop && !Done(trade.Sell(Lots,_Symbol,0,0,0,(flatten?"f":"t")+(string)s.entry))) return;
      ArrayRemove(sequences,i,1);
   }
}

void OnBar(datetime bar,double bid)
{
   datetime day=bar-bar%86400;
   int minute=(int)((bar-day)/60);
   if(previousDay && previousDay!=day && previousDay!=flattenedDay)
   {
      parent=FLAT;
      ExitSequences(true,0);
      if(failed) return;
   }
   previousDay=day;
   if(minute>=Cutoff(bar))
   {
      if(flattenedDay!=day)
      {
         parent=FLAT;
         ExitSequences(true,0);
         flattenedDay=day;
      }
      return;
   }
   MqlRates prev[1];
   if(CopyRates(_Symbol,PERIOD_M30,1,1,prev)!=1) return;
   ExitSequences(false,prev[0].close);
   if(failed) return;
   if(parent==VIRTUAL_LONG)
   {
      if(prev[0].close>=2*parentHigh-parentLow) parent=FLAT;
      return;
   }
   if(minute<60) { parent=FLAT; return; }
   if(prev[0].close>=prev[0].open) return;
   parentSignal=prev[0].time;
   parentHigh=prev[0].high;
   parentLow=prev[0].low;
   parent=(parentHigh>bid && parentHigh>parentLow)?ARMED:FLAT;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30 ||
      AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
   {
      Print("Select a netting Strategy Tester account and M30.");
      return INIT_FAILED;
   }
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(!MathIsValidNumber(RiskReward) || RiskReward<=0 || !MathIsValidNumber(Lots) ||
      step<=0 || Lots<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN) ||
      Lots>SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX) || MathAbs(Lots/step-MathRound(Lots/step))>1e-8)
      return INIT_PARAMETERS_INCORRECT;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFillingBySymbol(_Symbol);
   trade.LogLevel(LOG_LEVEL_ERRORS);
   visual=(bool)MQLInfoInteger(MQL_VISUAL_MODE);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   if(failed) return;
   ticks++;
   MqlTick quote;
   if(!SymbolInfoTick(_Symbol,quote)) { Fail("Missing quote"); return; }
   OnQuote(quote.bid);
   if(failed) return;
   datetime bar=iTime(_Symbol,PERIOD_M30,0);
   if(bar>0 && bar!=lastBar)
   {
      lastBar=bar;
      OnBar(bar,quote.bid);
   }
   if(visual)
   {
      string status="RTL third leg | Virtual parent: "+EnumToString(parent);
      for(int i=0;i<ArraySize(sequences);i++)
      {
         Sequence s=sequences[i];
         if(s.stop)
            status+="\nLong #"+(string)s.entry+" | SL "+DoubleToString(s.low,_Digits)+
                    " | close target "+DoubleToString(s.high+RiskReward*(s.high-s.low),_Digits);
         else status+="\nVirtual short | third-leg buy stop "+DoubleToString(s.high,_Digits);
      }
      Comment(status);
   }
}

double OnTester()
{
   if(failed) return -1;
   if(!HistorySelect(0,TimeCurrent())) return -1;
   int f=FileOpen(RunTag+"_deals.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(f==INVALID_HANDLE) { Print("Could not export deals: ",GetLastError()); return -1; }
   FileWrite(f,"order","time","side","inout","volume","price","comment");
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol) continue;
      FileWrite(f,HistoryDealGetInteger(d,DEAL_ORDER),HistoryDealGetInteger(d,DEAL_TIME),
                HistoryDealGetInteger(d,DEAL_TYPE),HistoryDealGetInteger(d,DEAL_ENTRY),
                HistoryDealGetDouble(d,DEAL_VOLUME),HistoryDealGetDouble(d,DEAL_PRICE),HistoryDealGetString(d,DEAL_COMMENT));
   }
   FileClose(f);
   return TesterStatistics(STAT_PROFIT);
}
