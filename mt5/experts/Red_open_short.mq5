// M30 short after a rise and a cross below the open. Strategy Tester only.
// Native orders use current quotes. The separate M1 audit uses completed bars only.
#property strict
#property version "1.10"
#property description "Red open short. Check Journal for the ambiguity-filtered M1 result."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input double MinRisePoints = 10.0; // MinRisePoints in index points
input double EntryTick = 0.25;     // One index tick below the open
input double Lots = 1.0;           // Contracts
input double FeePerSide = 0.51;    // Audit fee per contract per side
input bool NativeOrders = true;    // NativeOrders: place resting Sell Stops in tester
input string AuditFile = "";       // Optional filtered TSV filename in Common/Files

CTrade trade;
datetime currentBar = 0;
double opening = 0, peak = 0, rise = 0, valuePerPoint = 0;
bool eligible = false, consumed = false, timedOrders = false;
ulong pending = 0;
int placed=0, updated=0, cancelled=0, fills=0, late=0;
ENUM_ORDER_TYPE_TIME lifetime=ORDER_TIME_GTC;
int ledger = INVALID_HANDLE;
int assessed = 0, possible = 0, both = 0, higher = 0, retouch = 0;
int kept = 0, stopped = 0, wins = 0, failed = 0, missing = 0;
double net = 0, best = 0, maxDD = 0;

bool InSession(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar,d);
   int minute = d.hour*60 + d.min;
   int key = d.year*10000 + d.mon*100 + d.day;
   int cutoff = 1410;
   for(int i=0; i<EC_COUNT; ++i)
      if(EC_DATE[i]==key) { cutoff=EC_FLAT_MIN[i]; break; }
   return minute>=60 && minute+30<=cutoff;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30)
   {
      Print("Use M30 in Strategy Tester only.");
      return INIT_FAILED;
   }
   double tick=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double value=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(tick<=0 || value<=0 || step<=0 || MinRisePoints<=0 || EntryTick<=0 ||
      FeePerSide<0 || MathAbs(EntryTick/tick-MathRound(EntryTick/tick))>1e-7 ||
      Lots<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN) ||
      Lots>SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX) ||
      MathAbs(Lots/step-MathRound(Lots/step))>1e-7)
   {
      Print("Check positive rise, executable tick size, contract volume and fee.");
      return INIT_PARAMETERS_INCORRECT;
   }
   rise=NormalizeDouble(MathCeil(MinRisePoints/EntryTick-1e-9)*EntryTick,_Digits);
   if(rise<=0) return INIT_PARAMETERS_INCORRECT;
   valuePerPoint=value/tick;
   trade.SetTypeFillingBySymbol(_Symbol);
   timedOrders=(SymbolInfoInteger(_Symbol,SYMBOL_EXPIRATION_MODE)&SYMBOL_EXPIRATION_SPECIFIED)!=0;
   if(timedOrders) lifetime=ORDER_TIME_SPECIFIED;
   else if(NativeOrders && (SymbolInfoInteger(_Symbol,SYMBOL_EXPIRATION_MODE)&SYMBOL_EXPIRATION_GTC)==0)
   {
      Print("Symbol must support specified expiration or GTC pending orders.");
      return INIT_FAILED;
   }
   if(AuditFile!="" && !MQLInfoInteger(MQL_OPTIMIZATION))
   {
      ledger=FileOpen(AuditFile,FILE_COMMON|FILE_WRITE|FILE_CSV|FILE_UNICODE,'\t');
      if(ledger==INVALID_HANDLE) return INIT_FAILED;
      FileWrite(ledger,"bar","entry_minute","entry","stop","exit","stopped","net");
   }
   PrintFormat("Red open M30 | minimum %.4f | tick %.4f | value per point %.4f | native %s",
               rise,EntryTick,valuePerPoint,!NativeOrders?"off":(timedOrders?"timed sell stop":"GTC sell stop with timer"));
   return INIT_SUCCEEDED;
}

// The audit never sends, modifies or cancels an order. Read only the finished half hour.
// Reject the entire candle on its first ambiguous opportunity, even if a later cross is clear.
void Audit(datetime bar)
{
   MqlRates m[];
   int n=CopyRates(_Symbol,PERIOD_M1,bar,bar+1799,m);
   if(n<1 || m[0].time!=bar || m[n-1].time!=bar+1740) { missing++; return; }
   assessed++;
   double top=m[0].open;
   double arm=NormalizeDouble(top+rise,_Digits);
   double trigger=NormalizeDouble(top-EntryTick,_Digits);
   for(int i=0; i<n; ++i)
   {
      double known=MathMax(top,m[i].open);
      top=MathMax(known,m[i].high);
      if(top<arm || m[i].low>trigger) continue;
      possible++;
      if(known<arm) { both++; return; }
      bool gap=m[i].open<=trigger;
      if(!gap && m[i].high>known) { higher++; return; }
      if(!gap && m[i].high==known && m[i].close<known) { retouch++; return; }
      double entry=gap?m[i].open:trigger;
      double exitPrice=m[n-1].close;
      bool hit=false;
      for(int j=i; j<n; ++j)
         if(m[j].high>=known)
         {
            hit=true;
            exitPrice=MathMax(known,m[j].open);
            break;
         }
      double pnl=Lots*((entry-exitPrice)*valuePerPoint-2*FeePerSide);
      kept++;
      if(hit) stopped++;
      if(pnl>0) wins++;
      net+=pnl;
      best=MathMax(best,net);
      maxDD=MathMax(maxDD,best-net);
      if(ledger!=INVALID_HANDLE)
         FileWrite(ledger,TimeToString(bar),TimeToString(m[i].time),entry,known,exitPrice,hit,DoubleToString(pnl,2));
      return;
   }
}

bool Sent(bool ok,string action)
{
   uint rc=trade.ResultRetcode();
   if(ok && (rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_PLACED || rc==TRADE_RETCODE_NO_CHANGES))
      return true;
   failed++;
   if(failed<=5) Print(action," failed at ",TimeToString(TimeCurrent())," ",trade.ResultRetcodeDescription());
   return false;
}

// An order can fill before OnTick. Never cancel it or widen its SL after a fill.
void Reconcile()
{
   if(!pending || OrderSelect(pending)) return;
   EventKillTimer();
   if(!HistoryOrderSelect(pending))
   {
      Print("Cannot resolve pending ticket ",pending);
      failed++;
      TesterStop();
      return;
   }
   long state=HistoryOrderGetInteger(pending,ORDER_STATE);
   if(state==ORDER_STATE_FILLED)
   {
      fills++;
      if(HistoryOrderGetInteger(pending,ORDER_TIME_DONE)>=currentBar+1800)
      {
         late++;
         Print("Entry outside its M30 candle ",pending);
         TesterStop();
      }
   }
   else if(state==ORDER_STATE_EXPIRED || state==ORDER_STATE_CANCELED) cancelled++;
   else
   {
      Print("Unexpected pending order state ",state);
      failed++;
      TesterStop();
   }
   pending=0;
}

void CancelEntry()
{
   EventKillTimer();
   if(!pending) return;
   if(!Sent(trade.OrderDelete(pending),"Cancel sell stop") || OrderSelect(pending))
   {
      Print("Unconfirmed cancellation ",pending);
      TesterStop();
      return;
   }
   pending=0;
   cancelled++;
}

void OnTimer()
{
   Reconcile();
   CancelEntry();
}

void OnTick()
{
   MqlTick q;
   if(!SymbolInfoTick(_Symbol,q) || q.bid<=0) return;
   datetime bar=q.time-q.time%1800;
   Reconcile();
   if(bar!=currentBar)
   {
      if(pending) CancelEntry();
      if(eligible) Audit(currentBar);
      currentBar=bar;
      eligible=InSession(bar) && q.time<bar+60;
      opening=peak=q.bid;
      consumed=false;
   }
   if(!NativeOrders) return;
   if(PositionSelect(_Symbol))
   {
      if(PositionGetInteger(POSITION_TIME)>=bar) return;
      if(!Sent(trade.PositionClose(_Symbol),"Close at next M30") || PositionSelect(_Symbol)) return;
   }
   if(!eligible || (consumed && pending==0)) return;
   double trigger=NormalizeDouble(opening-EntryTick,_Digits);
   double old=peak;
   peak=MathMax(peak,q.bid);
   if(peak<NormalizeDouble(opening+rise,_Digits)) return;
   datetime expiry=timedOrders ? bar+1800 : 0;
   if(pending!=0)
   {
      if(peak>old)
      {
         if(!Sent(trade.OrderModify(pending,trigger,peak,0,lifetime,expiry),"Update stop"))
            CancelEntry();
         else updated++;
      }
      return;
   }
   consumed=true;
   // Cancel GTC between the last generated M1 close and the next M30 open.
   // Scheduling from the order tick also covers candles with missing final minutes.
   if(!timedOrders)
   {
      long delay=(long)(bar+1800)*1000-q.time_msc-100;
      if(delay<16) return;
      if(!EventSetMillisecondTimer((int)delay))
      {
         Print("Cannot schedule order cancellation ",GetLastError());
         failed++;
         TesterStop();
         return;
      }
   }
   if(!Sent(trade.SellStop(Lots,trigger,_Symbol,peak,0,lifetime,expiry,"Red open"),"Sell stop"))
   {
      EventKillTimer();
      return;
   }
   pending=trade.ResultOrder();
   if(!pending) { failed++; TesterStop(); return; }
   placed++;
}

double OnTester()
{
   Reconcile();
   PrintFormat("Sell stops | placed %d | updates %d | filled %d | cancelled %d | late %d | outstanding %d",
               placed,updated,fills,cancelled,late,pending!=0?1:0);
   if(ledger!=INVALID_HANDLE) FileFlush(ledger);
   PrintFormat("M1 audit | eligible %d | possible %d | ambiguous %d (rise %d, higher %d, retouch %d) | skipped incomplete %d",
               assessed,possible,both+higher+retouch,both,higher,retouch,missing);
   PrintFormat("M1 filtered | trades %d | stops %d | wins %d | net %.2f | realized DD %.2f | native errors %d",
               kept,stopped,wins,net,maxDD,failed);
   return net;
}

void OnDeinit(const int reason)
{
   EventKillTimer();
   if(ledger!=INVALID_HANDLE) FileClose(ledger);
}
