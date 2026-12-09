// Independent stop reversals of the virtual, long-only M30 RTL baseline.
#property strict
#property description "Strategy Tester: only shorts, one independent bracket per stopped virtual RTL long."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input double Lots=1.0;           // Per reversal
input double RiskReward=1.0;     // Short target (reward per unit of risk)
input string RunTag="rtl_reversed_short";

CTrade trade;
enum ParentState { FLAT, ARMED, VIRTUAL_LONG };
ParentState parent=FLAT;
double high, low;
ulong entryOrder;
struct ShortLeg
{
   ulong entry, coverStop, entryTick;
   double target;
};
ShortLeg legs[];
datetime lastBar, previousDay, flattenedDay;
ulong ticks;
int peak, errors;
bool visual;

void Fail(string message)
{
   Print("RTL reversed short: ",message);
   errors++;
   TesterStop();
}

bool Done(bool sent)
{
   uint rc=trade.ResultRetcode();
   if(sent && (rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_PLACED)) return true;
   Fail(trade.ResultRetcodeDescription());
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

bool WasFilled(ulong ticket)
{
   if(HistoryOrderSelect(ticket) && HistoryOrderGetInteger(ticket,ORDER_STATE)==ORDER_STATE_FILLED)
      return true;
   Fail("Unexpected terminal state for order "+(string)ticket);
   return false;
}

void ClearParent()
{
   if(entryOrder && !Done(trade.OrderDelete(entryOrder))) return;
   entryOrder=0;
   parent=FLAT;
}

void Cover(bool flatten, double closedBid)
{
   for(int i=ArraySize(legs)-1;i>=0;i--)
   {
      // The qualifying close must occur after entry. The current quote is the
      // new bar's first tick, so its immediately preceding tick was the close.
      if(!flatten && (closedBid>legs[i].target || ticks<=legs[i].entryTick+1)) continue;
      if(!Done(trade.OrderDelete(legs[i].coverStop))) return;
      if(!Done(trade.Buy(Lots,_Symbol,0,0,0,(flatten?"f":"t")+(string)legs[i].entry))) return;
      ArrayRemove(legs,i,1);
   }
}

void ProcessFills(double bid)
{
   for(int i=ArraySize(legs)-1;i>=0;i--)
      if(!OrderSelect(legs[i].coverStop))
      {
         if(!WasFilled(legs[i].coverStop)) return;
         ArrayRemove(legs,i,1);
      }
   if(entryOrder && !OrderSelect(entryOrder))
   {
      if(!WasFilled(entryOrder)) return;
      if(!Done(trade.BuyStop(Lots,high,_Symbol,0,0,ORDER_TIME_GTC,0,"s"+(string)entryOrder))) return;
      int n=ArraySize(legs);
      ArrayResize(legs,n+1);
      legs[n].entry=entryOrder;
      legs[n].coverStop=trade.ResultOrder();
      legs[n].target=low-RiskReward*(high-low);
      legs[n].entryTick=ticks;
      if(n+1>peak) peak=n+1;
      entryOrder=0;
      parent=FLAT;
   }
   if(parent==ARMED && bid>=high)
   {
      if(!Done(trade.SellStop(Lots,low,_Symbol,0,0,ORDER_TIME_GTC,0,"reversal"))) return;
      entryOrder=trade.ResultOrder();
      parent=VIRTUAL_LONG;
   }
   bool havePosition=PositionSelect(_Symbol);
   double volume=havePosition?PositionGetDouble(POSITION_VOLUME):0;
   if((havePosition && PositionGetInteger(POSITION_TYPE)!=POSITION_TYPE_SELL) ||
      MathAbs(volume-Lots*ArraySize(legs))>1e-8)
      Fail("Aggregate short volume differs from open reversal legs");
}

void ProcessBar(datetime bar,double bid)
{
   datetime day=bar-bar%86400;
   int minute=(int)((bar-day)/60);
   if(previousDay && day!=previousDay && flattenedDay!=previousDay)
   {
      ClearParent();
      if(errors) return;
      Cover(true,0);
      if(errors) return;
      flattenedDay=previousDay;
   }
   previousDay=day;
   if(minute>=Cutoff(bar))
   {
      if(flattenedDay!=day)
      {
         ClearParent();
         if(errors) return;
         Cover(true,0);
         flattenedDay=day;
      }
      return;
   }
   MqlRates prev[1];
   if(CopyRates(_Symbol,PERIOD_M30,1,1,prev)!=1) return;
   Cover(false,prev[0].close);
   if(errors) return;
   if(parent==VIRTUAL_LONG)
   {
      if(prev[0].close>=2*high-low) ClearParent();
      return;
   }
   if(minute<60) { ClearParent(); return; }
   if(prev[0].close>=prev[0].open) return;
   high=prev[0].high;
   low=prev[0].low;
   parent=(high>bid && high>low)?ARMED:FLAT;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30 ||
      AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
   {
      Print("Select a netting Strategy Tester account and M30.");
      return INIT_FAILED;
   }
   if(!MathIsValidNumber(RiskReward) || RiskReward<=0)
   {
      Print("Short reward-to-risk must be greater than zero.");
      return INIT_PARAMETERS_INCORRECT;
   }
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(step<=0 || Lots<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN) ||
      Lots>SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX) || MathAbs(Lots/step-MathRound(Lots/step))>1e-8)
      return INIT_PARAMETERS_INCORRECT;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFillingBySymbol(_Symbol);
   visual=(bool)MQLInfoInteger(MQL_VISUAL_MODE);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   if(errors) return;
   ticks++;
   MqlTick quote;
   if(!SymbolInfoTick(_Symbol,quote)) { Fail("Missing quote"); return; }
   ProcessFills(quote.bid);
   if(errors) return;
   datetime bar=iTime(_Symbol,PERIOD_M30,0);
   if(bar!=lastBar && bar>0)
   {
      lastBar=bar;
      ProcessBar(bar,quote.bid);
   }
   if(visual)
   {
      string status="RTL reversed short | Virtual parent: "+EnumToString(parent);
      if(parent!=FLAT) status+=StringFormat(" | high %.*f, low %.*f",_Digits,high,_Digits,low);
      status+="\nOpen reversal shorts: "+(string)ArraySize(legs);
      for(int i=0;i<ArraySize(legs);i++)
         status+="\n#"+(string)legs[i].entry+"   close target "+DoubleToString(legs[i].target,_Digits);
      Comment(status);
   }
}

double OnTester()
{
   int f=FileOpen(RunTag+"_deals.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(f==INVALID_HANDLE) { Print("Could not export deals: ",GetLastError()); return -1; }
   FileWrite(f,"order","time","side","inout","volume","price","profit","comment");
   HistorySelect(0,TimeCurrent());
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol) continue;
      FileWrite(f,HistoryDealGetInteger(d,DEAL_ORDER),HistoryDealGetInteger(d,DEAL_TIME),
                HistoryDealGetInteger(d,DEAL_TYPE),HistoryDealGetInteger(d,DEAL_ENTRY),
                HistoryDealGetDouble(d,DEAL_VOLUME),HistoryDealGetDouble(d,DEAL_PRICE),
                HistoryDealGetDouble(d,DEAL_PROFIT),HistoryDealGetString(d,DEAL_COMMENT));
   }
   FileClose(f);
   PrintFormat("RTL reversed short: errors=%d peak=%d",errors,peak);
   return errors ? -1 : TesterStatistics(STAT_PROFIT);
}
