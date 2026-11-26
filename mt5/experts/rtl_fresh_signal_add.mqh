// Native independent one-contract stops on one netting account.
#include <Trade/Trade.mqh>
input bool RequireFreshGeometry=true;
CTrade freshTrade;
ulong freshBuy, parentSell, freshSell;
double freshLow, parentLow;
bool added;
int freshErrors, freshPlaced;

bool FreshOK(bool sent)
{
   uint code=freshTrade.ResultRetcode();
   if(sent && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   Print("Fresh signal request failed: ",freshTrade.ResultRetcodeDescription());
   freshErrors++;
   return false;
}

void RemoveFreshTicket(ulong &ticket)
{
   if(ticket!=0 && OrderSelect(ticket) && !FreshOK(freshTrade.OrderDelete(ticket))) return;
   ticket=0;
}

void RemoveFreshOrders()
{
   RemoveFreshTicket(freshBuy);
   RemoveFreshTicket(parentSell);
   RemoveFreshTicket(freshSell);
}

void MaintainFreshStops()
{
   if(!PositionSelect(_Symbol))
   {
      RemoveFreshOrders();
      added=false;
      return;
   }
   if(added || PositionGetDouble(POSITION_VOLUME)!=2*Lots) return;
   added=true;
   freshBuy=0;
   // A netted position has one SL field. Replace it with two quantity-specific
   // sell stops before the next generated quote. Each can reduce only one unit.
   if(PositionGetDouble(POSITION_SL)!=0 && !FreshOK(freshTrade.PositionModify(_Symbol,0,0))) return;
   if(FreshOK(freshTrade.SellStop(Lots,parentLow,_Symbol,0,0,ORDER_TIME_GTC,0,"parent_stop")))
      parentSell=freshTrade.ResultOrder();
   if(FreshOK(freshTrade.SellStop(Lots,freshLow,_Symbol,0,0,ORDER_TIME_GTC,0,"add_stop")))
      freshSell=freshTrade.ResultOrder();
}

void CheckFreshSignal()
{
   if(added || !g_initialSet) return;
   datetime bar=iTime(_Symbol,_Period,0);
   MqlRates prev[1];
   if(!IsTradeWindow(bar) || CopyRates(_Symbol,_Period,1,1,prev)!=1 ||
      prev[0].time<g_entryTime || prev[0].time/86400!=bar/86400 || prev[0].close>=prev[0].open) return;
   RemoveFreshTicket(freshBuy);
   double high=prev[0].high, low=prev[0].low;
   double target=g_initialEntry+g_initialRisk;
   if(high<=SymbolInfoDouble(_Symbol,SYMBOL_BID)) return;
   if(RequireFreshGeometry && (low<=g_initialEntry || high>=target || high-low>target-high)) return;
   freshLow=low;
   parentLow=g_initialEntry-g_initialRisk;
   if(FreshOK(freshTrade.BuyStop(Lots,high,_Symbol,0,0,ORDER_TIME_GTC,0,"fresh_entry")))
   {
      freshBuy=freshTrade.ResultOrder();
      freshPlaced++;
   }
}

void ExportFreshDeals()
{
   int file=FileOpen(RunTag+"_deals.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(file==INVALID_HANDLE || !HistorySelect(0,TimeCurrent())) return;
   FileWrite(file,"deal","order","position","time","side","inout","volume","price","profit","comment");
   for(int i=0; i<HistoryDealsTotal(); i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol) continue;
      FileWrite(file,d,HistoryDealGetInteger(d,DEAL_ORDER),HistoryDealGetInteger(d,DEAL_POSITION_ID),
         HistoryDealGetInteger(d,DEAL_TIME),HistoryDealGetInteger(d,DEAL_TYPE),HistoryDealGetInteger(d,DEAL_ENTRY),
         HistoryDealGetDouble(d,DEAL_VOLUME),HistoryDealGetDouble(d,DEAL_PRICE),HistoryDealGetDouble(d,DEAL_PROFIT),
         HistoryDealGetString(d,DEAL_COMMENT));
   }
   FileClose(file);
   file=FileOpen(RunTag+"_check.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(file!=INVALID_HANDLE)
   {
      FileWrite(file,"errors","placed","gross","exits");
      FileWrite(file,freshErrors,freshPlaced,TesterStatistics(STAT_PROFIT),(int)TesterStatistics(STAT_TRADES));
      FileClose(file);
   }
}
