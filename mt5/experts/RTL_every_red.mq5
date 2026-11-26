// Historical tester only. Independent RTL brackets on one netting account.
#property strict
#include <Trade/Trade.mqh>
#include "early_closes.mqh"
input string RunTag="rtl_every_red_independent";
CTrade trade;
struct Leg { ulong buy; ulong stopOrder; double target; };
Leg legs[];
ulong pending;
double pendingHigh, pendingLow;
datetime lastBar, previousDay;
int errors, placed, peak, ledger=INVALID_HANDLE;

bool Success(bool sent)
{
   uint code=trade.ResultRetcode();
   if(sent && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   Print("Order failure ",trade.ResultRetcodeDescription());
   errors++;
   TesterStop();
   return false;
}

int Cutoff(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar,d);
   int date=d.year*10000+d.mon*100+d.day;
   for(int i=0;i<EC_COUNT;i++) if(EC_DATE[i]==date) return EC_FLAT_MIN[i];
   return 1410;
}

void CancelBuy()
{
   if(pending && OrderSelect(pending) && !Success(trade.OrderDelete(pending))) return;
   pending=0;
}

void Synchronize()
{
   for(int i=ArraySize(legs)-1;i>=0;i--)
      if(!OrderSelect(legs[i].stopOrder)) ArrayRemove(legs,i,1);
   if(pending && !OrderSelect(pending))
   {
      if(!HistoryOrderSelect(pending) || HistoryOrderGetInteger(pending,ORDER_STATE)!=ORDER_STATE_FILLED)
      { errors++; TesterStop(); return; }
      int n=ArraySize(legs);
      if(!Success(trade.SellStop(1,pendingLow,_Symbol,0,0,ORDER_TIME_GTC,0,"s"+(string)pending))) return;
      ArrayResize(legs,n+1);
      legs[n].buy=pending;
      legs[n].stopOrder=trade.ResultOrder();
      legs[n].target=2*pendingHigh-pendingLow;
      pending=0;
      if(n+1>peak) peak=n+1;
   }
   double volume=PositionSelect(_Symbol)?PositionGetDouble(POSITION_VOLUME):0;
   if(volume!=ArraySize(legs) || (volume>0 && PositionGetInteger(POSITION_TYPE)!=POSITION_TYPE_BUY))
   { errors++; TesterStop(); }
}

void ExitLegs(bool flatten, double barClose)
{
   for(int i=ArraySize(legs)-1;i>=0;i--)
   {
      if(!flatten && barClose<legs[i].target) continue;
      if(!Success(trade.OrderDelete(legs[i].stopOrder))) return;
      string label=(flatten?"f":"t")+(string)legs[i].buy;
      if(!Success(trade.Sell(1,_Symbol,0,0,0,label))) return;
      ArrayRemove(legs,i,1);
   }
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30 ||
      AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING) return INIT_FAILED;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFilling(ORDER_FILLING_RETURN);
   ledger=FileOpen(RunTag+"_deals.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   return ledger==INVALID_HANDLE ? INIT_FAILED : INIT_SUCCEEDED;
}

void OnTick()
{
   Synchronize();
   if(errors) return;
   datetime bar=iTime(_Symbol,_Period,0);
   if(bar==lastBar) return;
   lastBar=bar;
   datetime day=bar-bar%86400;
   int minute=(int)((bar-day)/60);
   bool locked=minute>=Cutoff(bar);
   if((previousDay && previousDay!=day) || locked)
   {
      CancelBuy();
      ExitLegs(true,0);
   }
   previousDay=day;
   if(locked || errors) return;
   MqlRates prev[1];
   if(CopyRates(_Symbol,_Period,1,1,prev)!=1) return;
   ExitLegs(false,prev[0].close);
   if(minute<60) { CancelBuy(); return; }
   if(prev[0].close>=prev[0].open) return;
   CancelBuy();
   if(prev[0].high<=SymbolInfoDouble(_Symbol,SYMBOL_BID) || errors) return;
   if(Success(trade.BuyStop(1,prev[0].high,_Symbol,0,0,ORDER_TIME_GTC,0,"b"+(string)(long)prev[0].time)))
   {
      pending=trade.ResultOrder();
      pendingHigh=prev[0].high;
      pendingLow=prev[0].low;
      placed++;
   }
}

double OnTester()
{
   HistorySelect(0,TimeCurrent());
   FileWrite(ledger,"deal","order","time","side","inout","volume","price","profit","comment");
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol) continue;
      FileWrite(ledger,d,HistoryDealGetInteger(d,DEAL_ORDER),HistoryDealGetInteger(d,DEAL_TIME),
        HistoryDealGetInteger(d,DEAL_TYPE),HistoryDealGetInteger(d,DEAL_ENTRY),HistoryDealGetDouble(d,DEAL_VOLUME),
        HistoryDealGetDouble(d,DEAL_PRICE),HistoryDealGetDouble(d,DEAL_PROFIT),HistoryDealGetString(d,DEAL_COMMENT));
   }
   FileClose(ledger);
   int f=FileOpen(RunTag+"_stats.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(f!=INVALID_HANDLE)
   {
      FileWrite(f,"placed","peak","errors","exits","gross","gross_equity_dd");
      FileWrite(f,placed,peak,errors,(int)TesterStatistics(STAT_TRADES),TesterStatistics(STAT_PROFIT),
                TesterStatistics(STAT_EQUITY_DD));
      FileClose(f);
   }
   return TesterStatistics(STAT_PROFIT);
}
