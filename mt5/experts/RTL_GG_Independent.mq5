// Independent breakouts, one position per strategy. The second can also trade red highs.
// Historical MT5 Strategy Tester only. A netted position has one shared SL,
// so each leg has its own quantity-specific closing sell stop instead.
#property strict
#property version "1.30"
#property description "M30 netting tester. Independent entries with optional linked GG protection."
#property description "Targets use completed closes. Orange = RTL, blue = GG or second RTL."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input group "RTL  |  red candle breakout"
input bool   EnableRTL = true;
input double RTLLots = 1.0;           // RTL contracts
input double RTLExitR = 0.1;          // RTL close threshold in R
input double RTLBeTriggerR = 0.0;     // RTL move stop to entry at M30 close in R (0 = off)
input group "Second leg  |  GG by default"
input bool SecondLegUsesRed = false;  // Trade red highs on the second leg too
input double SharedRiskUSD = 0.0;     // Two RTL legs: gross USD risk to both stops (0 = unlimited)
input bool   EnableGG = true;
input double GGLots = 1.0;            // GG contracts
input double GGExitR = 1.0;           // GG close threshold in R
input double GGBeTriggerR = 0.0;      // GG move stop to entry at M30 close in R (0 = off)
input bool GGBeOnRTLProfit = false;   // GG to BE on profitable RTL target if GG is in profit
input group "Shared settings"
input double MaxSignalPoints = 200.0; // Maximum range in price units (0 = unlimited)
input double FeePerSide = 0.51;       // Fee per contract per side for the EA's estimates
input bool ShowVisuals = true;        // Visual mode status and close thresholds
input string TradeExport = "";        // Optional per-leg TSV filename in Common\Files

struct Leg
{
   string name;
   bool enabled,green,atBE,paidTarget;
   double lots,rr,beR;
   ulong pending,stop;
   datetime submitted,entered;
   double high,low,entry,target;
   int closed,beMoves,beHits,beGaps;
   double gross;
};

Leg rtl,gg;
CTrade trade;
datetime previousBar;
double dollarsPerPoint,net,peak,maxDD;
int ledger=INVALID_HANDLE;
bool failed,visual;

bool Fail(string message)
{
   if(!failed) Print("Independent legs test stopped. ",message);
   failed=true;
   TesterStop();
   return false;
}

bool Sent(bool ok,string action)
{
   uint code=trade.ResultRetcode();
   if(ok && (code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_PLACED)) return true;
   return Fail(action+" failed. "+trade.ResultRetcodeDescription());
}

bool Configure(Leg &leg,string name,bool green,bool enabled,double lots,double rr,double beR)
{
   leg.name=name;
   leg.green=green;
   leg.enabled=enabled;
   leg.lots=lots;
   leg.rr=rr;
   leg.beR=beR;
   if(!enabled) return true;
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(!MathIsValidNumber(rr) || rr<=0 || !MathIsValidNumber(lots) || step<=0 ||
      lots<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN) || lots>SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX) ||
      MathAbs(lots/step-MathRound(lots/step))>1e-8)
   {
      Print(name," needs a positive R and a valid contract quantity.");
      return false;
   }
   if(!MathIsValidNumber(beR) || beR<0 || beR>=rr)
   {
      Print(name," BE trigger must be zero (off) or positive and below its close threshold.");
      return false;
   }
   return true;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30 ||
      AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
   {
      Print("Use the netting Strategy Tester on M30 with session-clock history.");
      return INIT_FAILED;
   }
   if((!EnableRTL && !EnableGG) || !MathIsValidNumber(MaxSignalPoints) || MaxSignalPoints<0 ||
      !MathIsValidNumber(FeePerSide) || FeePerSide<0 ||
      !Configure(rtl,"RTL",false,EnableRTL,RTLLots,RTLExitR,RTLBeTriggerR) ||
      !Configure(gg,SecondLegUsesRed ? "RTL2" : "GG",!SecondLegUsesRed,EnableGG,GGLots,GGExitR,GGBeTriggerR))
      return INIT_PARAMETERS_INCORRECT;
   if(!MathIsValidNumber(SharedRiskUSD) || SharedRiskUSD<0 ||
      (SharedRiskUSD>0 && (!SecondLegUsesRed || AccountInfoString(ACCOUNT_CURRENCY)!="USD")))
   {
      Print("Shared risk requires two red signals and a USD tester account.");
      return INIT_PARAMETERS_INCORRECT;
   }
   if(SecondLegUsesRed && GGBeOnRTLProfit) return INIT_PARAMETERS_INCORRECT;
   if(GGBeOnRTLProfit && (!EnableRTL || !EnableGG || GGBeTriggerR!=0))
   {
      Print("Linked GG breakeven needs both legs enabled and the independent GG trigger set to zero.");
      return INIT_PARAMETERS_INCORRECT;
   }

   double tick=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double value=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   if(tick<=0 || value<=0)
   {
      Print("Expected a futures symbol with a fixed tick size and value.");
      return INIT_FAILED;
   }
   dollarsPerPoint=value/tick;
   trade.SetDeviationInPoints(0);
   trade.SetTypeFilling(ORDER_FILLING_RETURN);
   trade.LogLevel(LOG_LEVEL_ERRORS);
   visual=ShowVisuals && MQLInfoInteger(MQL_VISUAL_MODE);
   if(TradeExport!="" && !MQLInfoInteger(MQL_OPTIMIZATION))
   {
      ledger=FileOpen(TradeExport,FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
      if(ledger==INVALID_HANDLE)
      {
         Print("Cannot create trade export. Error ",GetLastError());
         return INIT_FAILED;
      }
      FileWrite(ledger,"strategy","submitted","entry_time","fill","sl","target","exit_time",
                "exit_price","reason","lots","gross","net");
   }
   return INIT_SUCCEEDED;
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

// Read only this order's deal. POSITION_PRICE_OPEN averages overlapping fills.
bool Fill(ulong ticket,double lots,double &price,datetime &when)
{
   if(!ticket || !HistoryOrderSelect(ticket) || HistoryOrderGetInteger(ticket,ORDER_STATE)!=ORDER_STATE_FILLED)
      return Fail("Expected a filled order "+(string)ticket);
   when=(datetime)HistoryOrderGetInteger(ticket,ORDER_TIME_DONE);
   if(!HistorySelect(when,when+1)) return Fail("Cannot read the fill history.");
   for(int i=HistoryDealsTotal()-1;i>=0;i--)
   {
      ulong deal=HistoryDealGetTicket(i);
      if((ulong)HistoryDealGetInteger(deal,DEAL_ORDER)!=ticket) continue;
      if(MathAbs(HistoryDealGetDouble(deal,DEAL_VOLUME)-lots)>1e-8)
         return Fail("Partial fills are unsupported in this historical test.");
      price=HistoryDealGetDouble(deal,DEAL_PRICE);
      return true;
   }
   return Fail("Missing deal for order "+(string)ticket);
}

bool RecordExit(Leg &leg,ulong ticket,string reason)
{
   double price;
   datetime when;
   // Resting stops are identified by their order ticket. For a synchronous
   // market exit the trade result itself carries the closing deal.
   if(ticket)
   {
      if(!Fill(ticket,leg.lots,price,when)) return false;
   }
   else
   {
      ulong deal=trade.ResultDeal();
      if(trade.ResultRetcode()!=TRADE_RETCODE_DONE || !deal || !HistoryDealSelect(deal) ||
         MathAbs(HistoryDealGetDouble(deal,DEAL_VOLUME)-leg.lots)>1e-8 ||
         HistoryDealGetInteger(deal,DEAL_TYPE)!=DEAL_TYPE_SELL)
         return Fail(leg.name+" market exit did not complete in full.");
      price=HistoryDealGetDouble(deal,DEAL_PRICE);
      when=(datetime)HistoryDealGetInteger(deal,DEAL_TIME);
   }
   double pnl=(price-leg.entry)*leg.lots*dollarsPerPoint;
   leg.paidTarget=(reason=="target" && price>leg.entry);
   leg.gross+=pnl;
   leg.closed++;
   leg.stop=0;
   leg.atBE=false;
   if(ledger!=INVALID_HANDLE)
      FileWrite(ledger,leg.name,(long)leg.submitted,(long)leg.entered,leg.entry,leg.low,leg.target,
                (long)when,price,reason,leg.lots,pnl,pnl-2*FeePerSide*leg.lots);
   return true;
}

bool Synchronize(Leg &leg)
{
   if(leg.stop && !OrderSelect(leg.stop))
   {
      if(leg.atBE) leg.beHits++;
      return RecordExit(leg,leg.stop,leg.atBE ? "breakeven" : "sl");
   }
   if(!leg.pending || OrderSelect(leg.pending)) return true;
   if(!Fill(leg.pending,leg.lots,leg.entry,leg.entered)) return false;
   leg.pending=0;
   if(leg.entry<=leg.low) return Fail(leg.name+" fill at or below its stop.");
   leg.target=leg.entry+leg.rr*(leg.entry-leg.low);
   if(!Sent(trade.SellStop(leg.lots,leg.low,_Symbol,0,0,ORDER_TIME_GTC,0,leg.name+" stop"),
            leg.name+" stop")) return false;
   leg.stop=trade.ResultOrder();
   if(!leg.stop) return Fail(leg.name+" protective ticket missing.");
   return true;
}

bool CheckPosition()
{
   double expected=(rtl.stop ? rtl.lots : 0)+(gg.stop ? gg.lots : 0);
   bool held=PositionSelect(_Symbol);
   double volume=held ? PositionGetDouble(POSITION_VOLUME) : 0;
   if(MathAbs(volume-expected)>1e-8 || (held && PositionGetInteger(POSITION_TYPE)!=POSITION_TYPE_BUY))
      return Fail("Net position does not match the two strategies.");
   return true;
}

bool Cancel(Leg &leg)
{
   if(!leg.pending) return true;
   if(!Sent(trade.OrderDelete(leg.pending),leg.name+" cancel entry")) return false;
   leg.pending=0;
   return true;
}

bool CloseLeg(Leg &leg,string reason)
{
   if(!leg.stop) return true;
   if(!Sent(trade.OrderDelete(leg.stop),leg.name+" cancel stop")) return false;
   if(!Sent(trade.Sell(leg.lots,_Symbol,0,0,0,leg.name+" "+reason),leg.name+" exit")) return false;
   return RecordExit(leg,0,reason);
}

bool Flatten(string reason)
{
   return Cancel(rtl) && Cancel(gg) && CloseLeg(rtl,reason) && CloseLeg(gg,reason);
}

// Only this leg's stop moves. Keep the original low for R, target and export.
bool MoveToEntry(Leg &leg)
{
   if(!Sent(trade.OrderModify(leg.stop,leg.entry,0,0,ORDER_TIME_GTC,0),leg.name+" BE stop"))
      return false;
   if(!OrderSelect(leg.stop) || MathAbs(OrderGetDouble(ORDER_PRICE_OPEN)-leg.entry)>1e-8)
      return Fail(leg.name+" BE stop was not moved to its own fill.");
   leg.atBE=true;
   leg.beMoves++;
   return true;
}

bool ManageOpen(Leg &leg,double close,double bid)
{
   if(close>=leg.target) return CloseLeg(leg,"target");
   if(leg.beR==0 || leg.atBE || close<leg.entry+leg.beR*(leg.entry-leg.low)) return true;
   // The qualifying close is known only at this quote. Never assume a fill
   // at entry when the first bid is already at or through it.
   if(bid<=leg.entry)
   {
      leg.beGaps++;
      return CloseLeg(leg,"breakeven_gap");
   }
   return MoveToEntry(leg);
}

double ReservedRisk(const Leg &leg)
{
   if(leg.stop && !leg.atBE) return (leg.entry-leg.low)*leg.lots*dollarsPerPoint;
   if(leg.pending) return (leg.high-leg.low)*leg.lots*dollarsPerPoint;
   return 0;
}

bool Decide(Leg &leg,const MqlRates &prev,bool eligible,double bid)
{
   leg.paidTarget=false; // Only a sale in this decision can trigger the other leg.
   if(!leg.enabled) return true;
   // A target exit uses up this leg's decision on the bar. A stop that
   // filled at or before this opening quote leaves the leg free to arm.
   if(leg.stop) return ManageOpen(leg,prev.close,bid);
   if(!eligible) return Cancel(leg);
   bool signal=leg.green ? prev.close>prev.open : prev.close<prev.open;
   if(!signal) return true; // Opposite colour or doji keeps the order alive.
   if(!Cancel(leg)) return false;
   if(prev.high<=bid) return true;
   if(SharedRiskUSD>0)
   {
      double risk=(prev.high-prev.low)*leg.lots*dollarsPerPoint;
      if(ReservedRisk(rtl)+ReservedRisk(gg)+risk>SharedRiskUSD) return true;
   }
   if(!Sent(trade.BuyStop(leg.lots,prev.high,_Symbol,0,0,ORDER_TIME_GTC,0,leg.name+" entry"),
            leg.name+" entry")) return false;
   leg.pending=trade.ResultOrder();
   if(!leg.pending) return Fail(leg.name+" entry ticket missing.");
   leg.high=prev.high;
   leg.low=prev.low;
   leg.submitted=TimeCurrent();
   return true;
}

bool NewBar(datetime bar,double bid,ulong priorGGStop)
{
   datetime day=bar-bar%86400;
   bool rollover=previousBar!=0 && previousBar-previousBar%86400!=day;
   previousBar=bar;
   if(rollover && !Flatten("fallback")) return false;
   int minute=(int)((bar-day)/60);
   if(minute>=Cutoff(bar)) return Flatten("flatten");
   MqlRates prev[1];
   if(CopyRates(_Symbol,PERIOD_M30,1,1,prev)!=1) return true;
   double width=prev[0].high-prev[0].low;
   bool eligible=minute>=60 && width>=_Point && (MaxSignalPoints==0 || width<=MaxSignalPoints);
   if(SharedRiskUSD>0)
   {
      // Settle exits before sizing. A target exit consumes this bar for that leg.
      bool firstFree=!rtl.stop,secondFree=!gg.stop;
      if(!firstFree && !ManageOpen(rtl,prev[0].close,bid)) return false;
      if(!secondFree && !ManageOpen(gg,prev[0].close,bid)) return false;
      // Both red signals replace old reservations. Give the first leg priority.
      if(prev[0].close<prev[0].open && (!Cancel(rtl) || !Cancel(gg))) return false;
      if(firstFree && !Decide(rtl,prev[0],eligible,bid)) return false;
      return !secondFree || Decide(gg,prev[0],eligible,bid);
   }
   if(!Decide(rtl,prev[0],eligible,bid) || !Decide(gg,prev[0],eligible,bid)) return false;
   // A resting stop or GG's own target wins. A new GG fill on this quote
   // has no prior protective ticket and cannot inherit the RTL exit.
   if(GGBeOnRTLProfit && rtl.paidTarget && gg.stop && gg.stop==priorGGStop &&
      !gg.atBE && bid>gg.entry)
      return MoveToEntry(gg);
   return true;
}

double Mark(const Leg &leg,double bid)
{
   if(!leg.enabled) return 0;
   double realised=leg.gross-2*FeePerSide*leg.lots*leg.closed;
   if(!leg.stop) return realised;
   return realised+leg.lots*((bid-leg.entry)*dollarsPerPoint-FeePerSide);
}

string Status(const Leg &leg,double bid)
{
   if(!leg.enabled) return leg.name+"    off";
   string state="flat";
   if(leg.pending)
      state="buy stop "+DoubleToString(leg.high,_Digits)+"    risk to "+DoubleToString(leg.low,_Digits);
   if(leg.stop)
      state="long "+DoubleToString(leg.entry,_Digits)+"    stop "+
            DoubleToString(leg.atBE ? leg.entry : leg.low,_Digits)+(leg.atBE ? " (BE)" : "")+
            "    close >= "+DoubleToString(leg.target,_Digits+1);
   return leg.name+"    "+state+"    |    "+(string)leg.closed+" closed    |    net "+DoubleToString(Mark(leg,bid),2);
}

void TargetLine(const Leg &leg,color shade)
{
   string name=leg.name+" close threshold";
   if(!leg.stop)
   {
      if(ObjectFind(0,name)>=0) ObjectDelete(0,name);
      return;
   }
   ObjectCreate(0,name,OBJ_HLINE,0,0,leg.target);
   ObjectSetInteger(0,name,OBJPROP_COLOR,shade);
   ObjectSetInteger(0,name,OBJPROP_STYLE,STYLE_DASH);
   ObjectSetString(0,name,OBJPROP_TOOLTIP,name+"  "+DoubleToString(leg.target,_Digits+1));
}

void OnTick()
{
   if(failed) return;
   MqlTick tick;
   if(!SymbolInfoTick(_Symbol,tick)) return;
   datetime bar=tick.time-tick.time%1800;
   bool fresh=bar!=previousBar;
   ulong oldRTL=rtl.stop,oldGG=gg.stop;
   // Pending orders execute before the EA receives this quote.
   if(!Synchronize(rtl) || !Synchronize(gg)) return;
   if(fresh && !NewBar(bar,tick.bid,oldGG)) return;
   bool changed=oldRTL!=rtl.stop || oldGG!=gg.stop;
   if((fresh || changed) && !CheckPosition()) return;

   net=Mark(rtl,tick.bid)+Mark(gg,tick.bid);
   peak=MathMax(peak,net);
   maxDD=MathMax(maxDD,peak-net);
   if(visual)
   {
      if(changed)
      {
         TargetLine(rtl,clrDarkOrange);
         TargetLine(gg,clrDeepSkyBlue);
      }
      Comment("RTL + ",gg.name,"    M30    |    estimated net ",DoubleToString(net,2),
              "    |    DD ",DoubleToString(peak-net,2),"    |    max DD ",DoubleToString(maxDD,2),
              "\n",Status(rtl,tick.bid),"\n",Status(gg,tick.bid));
   }
}

double OnTester()
{
   if(failed) return -1;
   if(ledger!=INVALID_HANDLE) FileFlush(ledger);
   if(rtl.stop || gg.stop)
   {
      Print("Test ended before session flatten. The summary and export omit tester-forced exits.");
      return -1;
   }
   double ratio=maxDD>0 ? net/maxDD : 0;
   if(GGBeOnRTLProfit || (rtl.enabled && rtl.beR>0) || (gg.enabled && gg.beR>0))
      PrintFormat("BE moves / stop fills / immediate exits | RTL %d / %d / %d | GG %d / %d / %d",
                  rtl.beMoves,rtl.beHits,rtl.beGaps,gg.beMoves,gg.beHits,gg.beGaps);
   PrintFormat("RTL %d closed, gross %.2f | %s %d closed, gross %.2f | total gross %.2f",
               rtl.closed,rtl.gross,gg.name,gg.closed,gg.gross,rtl.gross+gg.gross);
   PrintFormat("At %.2f per side | estimated net %.2f | max equity DD %.2f | net/DD %.4f",
               FeePerSide,net,maxDD,ratio);
   return ratio;
}

void OnDeinit(const int reason)
{
   if(ledger!=INVALID_HANDLE) FileClose(ledger);
   if(visual)
   {
      Comment("");
      ObjectDelete(0,"RTL close threshold");
      ObjectDelete(0,gg.name+" close threshold");
   }
}
