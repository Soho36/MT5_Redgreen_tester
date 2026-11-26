// Independent second-contract execution on the archived RTL trade schedule.
#property strict
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

input string RunTag = "rtl_reclaim_add_20261126";
CTrade trade;
int tape=INVALID_HANDLE, logFile=INVALID_HANDLE;
long parent=0;
datetime entered, expires, breakout, lastBar;
double level, target;
bool confirmed=false, attempted=false;
int parentsRead=0, failures=0;

void NextParent()
{
   parent=0;
   if(FileIsEnding(tape)) return;
   parent=(long)FileReadNumber(tape);
   entered=(datetime)(long)FileReadNumber(tape);
   expires=(datetime)(long)FileReadNumber(tape);
   level=FileReadNumber(tape);
   double originalStop=FileReadNumber(tape);
   target=2*level-originalStop;
   breakout=entered-entered%1800;
   confirmed=false;
   attempted=false;
   parentsRead++;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period!=PERIOD_M30) return INIT_FAILED;
   tape=FileOpen(RunTag+"_parents.tsv",FILE_READ|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   logFile=FileOpen(RunTag+"_decisions.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(tape==INVALID_HANDLE || logFile==INVALID_HANDLE) return INIT_FAILED;
   FileWrite(logFile,"parent","bar","stage","ask","stop","order");
   trade.SetDeviationInPoints(0);
   trade.SetTypeFilling(ORDER_FILLING_RETURN);
   NextParent();
   return INIT_SUCCEEDED;
}

bool WindowOpen(datetime bar)
{
   MqlDateTime d;
   TimeToStruct(bar,d);
   int date=d.year*10000+d.mon*100+d.day, minute=d.hour*60+d.min;
   int cutoff=1410;
   for(int i=0;i<EC_COUNT;i++)
      if(EC_DATE[i]==date) { cutoff=EC_FLAT_MIN[i]; break; }
   return minute>=60 && minute<cutoff;
}

void OnTick()
{
   datetime now=TimeCurrent();
   while(parent!=0 && now>=expires)
   {
      if(PositionSelect(_Symbol) && (!trade.PositionClose(_Symbol) || trade.ResultRetcode()!=TRADE_RETCODE_DONE))
      {
         failures++;
         return;
      }
      NextParent();
   }
   datetime bar=iTime(_Symbol,_Period,0);
   if(bar==lastBar) return;
   lastBar=bar;
   if(parent==0 || now<entered || attempted || bar<breakout+3600 ||
      bar/86400!=breakout/86400 || !WindowOpen(bar)) return;
   MqlRates prev[1];
   if(CopyRates(_Symbol,_Period,1,1,prev)!=1 || prev[0].time!=bar-1800) return;
   if(bar==breakout+3600)
   {
      confirmed=prev[0].close>level && prev[0].close<target;
      if(confirmed) FileWrite(logFile,parent,(long)bar,"confirmed",0,0,0);
      return;
   }
   if(!confirmed || prev[0].low>level || prev[0].close<=level) return;
   attempted=true;
   double tick=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double stop=NormalizeDouble(prev[0].low-tick,_Digits);
   MqlTick quote;
   if(!SymbolInfoTick(_Symbol,quote)) { failures++; return; }
   if(quote.bid<=stop || quote.ask>=target || quote.ask-stop>target-quote.ask)
   {
      FileWrite(logFile,parent,(long)bar,"skip",quote.ask,stop,0);
      return;
   }
   if(!trade.Buy(1.0,_Symbol,quote.ask,stop,0) || trade.ResultRetcode()!=TRADE_RETCODE_DONE)
   {
      failures++;
      Print("Reclaim add failed: ",trade.ResultRetcodeDescription());
      return;
   }
   FileWrite(logFile,parent,(long)bar,"filled",quote.ask,stop,trade.ResultOrder());
}

double OnTester()
{
   FileFlush(logFile);
   int f=FileOpen(RunTag+"_stats.tsv",FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,'\t');
   if(f==INVALID_HANDLE) return 0;
   FileWrite(f,"parents","trades","gross","failures");
   FileWrite(f,parentsRead,(int)TesterStatistics(STAT_TRADES),TesterStatistics(STAT_PROFIT),failures);
   FileClose(f);
   return TesterStatistics(STAT_PROFIT);
}

void OnDeinit(const int reason)
{
   if(tape!=INVALID_HANDLE) FileClose(tape);
   if(logFile!=INVALID_HANDLE) FileClose(logFile);
}
