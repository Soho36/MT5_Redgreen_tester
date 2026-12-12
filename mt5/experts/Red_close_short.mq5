// Sell a completed red M30 candle on its first subsequent tradable quote.
#property strict
#property description "Short a red M30 close with SL at its high and a candle-low or reward/risk TP."
#include <Trade/Trade.mqh>
#include "early_closes.mqh"

enum TargetExitMode
{
   RESTING_TP = 0,       // Resting TP
   M30_CLOSE = 1         // Confirm at M30 close
};

input double Lots = 1.0; // Position volume in the tester symbol's units
input double RiskReward = 0.0; // RiskReward: 0 = candle low; positive = reward / risk
input TargetExitMode ExitMode = RESTING_TP;

CTrade trade;
double priceTick = 0;
double signalLow = 0;
datetime processedBar = 0;
datetime sessionDate = 0;
int cutoffMinute = 1410;
int entries = 0, zeroDistance = 0, bracketSkipped = 0, rejected = 0;

int SessionCutoff(const MqlDateTime &date)
{
   int key = date.year * 10000 + date.mon * 100 + date.day;
   for(int i = 0; i < EC_COUNT; i++)
      if(EC_DATE[i] == key) return EC_FLAT_MIN[i];
   return 1410;
}

bool Filled()
{
   return trade.ResultRetcode() == TRADE_RETCODE_DONE ||
          trade.ResultRetcode() == TRADE_RETCODE_DONE_PARTIAL;
}

int OnInit()
{
   if(!MQLInfoInteger(MQL_TESTER) || _Period != PERIOD_M30)
   {
      Print("Select M30 in Strategy Tester.");
      return INIT_FAILED;
   }
   priceTick = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   if(!MathIsValidNumber(RiskReward) || RiskReward < 0 || priceTick <= 0)
      return INIT_PARAMETERS_INCORRECT;
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   if(step <= 0 || Lots < SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN) ||
      Lots > SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX) ||
      MathAbs(Lots / step - MathRound(Lots / step)) > 1e-7)
      return INIT_PARAMETERS_INCORRECT;
   trade.SetTypeFillingBySymbol(_Symbol);
   return INIT_SUCCEEDED;
}

// Called with the short selected. Retry missing data or failed exits on the next tick.
bool CheckCloseTarget()
{
   double barClose = iClose(_Symbol, PERIOD_M30, 1);
   if(barClose == 0) return false;
   double entry = PositionGetDouble(POSITION_PRICE_OPEN);
   double risk = PositionGetDouble(POSITION_SL) - entry;
   double target = RiskReward == 0 ? signalLow : entry - RiskReward * risk;
   if(barClose > target) return true;

   if(!trade.PositionClose(_Symbol) || !Filled())
   {
      Print("Target exit failed: ", trade.ResultRetcodeDescription());
      return false;
   }
   return !PositionSelect(_Symbol);
}

void OnTick()
{
   MqlTick tick;
   if(!SymbolInfoTick(_Symbol, tick)) return;
   datetime date = tick.time - tick.time % 86400;
   if(date != sessionDate)
   {
      MqlDateTime parts;
      TimeToStruct(date, parts);
      cutoffMinute = SessionCutoff(parts);
      sessionDate = date;
   }
   int minute = (int)((tick.time - date) / 60);
   if(PositionSelect(_Symbol))
   {
      // Retry an unsuccessful flatten on the following quote.
      if(minute >= cutoffMinute || PositionGetInteger(POSITION_TIME) < date)
         if(!trade.PositionClose(_Symbol) || !Filled())
            Print("Flatten failed: ", trade.ResultRetcodeDescription());
   }

   datetime bar = tick.time - tick.time % 1800;
   if(bar == processedBar) return;
   if(PositionSelect(_Symbol))
   {
      if(ExitMode == M30_CLOSE && minute < cutoffMinute &&
         PositionGetInteger(POSITION_TIME) >= date && !CheckCloseTarget())
         return;
      // As in RTL and GG, a bar used for position management cannot trigger another entry.
      processedBar = bar;
      return;
   }
   if(minute < 60 || minute >= cutoffMinute)
   {
      processedBar = bar;
      return;
   }

   MqlRates signal[1];
   MqlRates previousMinute[1];
   if(CopyRates(_Symbol, PERIOD_M30, 1, 1, signal) != 1 ||
      CopyRates(_Symbol, PERIOD_M1, bar - 60, 1, previousMinute) != 1)
      return;
   processedBar = bar;
   if(signal[0].time != bar - 1800 || previousMinute[0].time != bar - 60 ||
      signal[0].close >= signal[0].open)
      return;
   double sl = signal[0].high;
   if(RiskReward == 0 && signal[0].close == signal[0].low)
   {
      zeroDistance++;
      return;
   }
   double tp = 0;
   if(ExitMode == RESTING_TP)
   {
      tp = signal[0].low;
      if(RiskReward > 0)
      {
         double risk = sl - tick.bid;
         double rewardTicks = MathMax(1.0, MathRound(RiskReward * risk / priceTick));
         tp = NormalizeDouble(tick.bid - rewardTicks * priceTick, _Digits);
      }
      if(!MathIsValidNumber(tp) || tp <= 0)
      {
         bracketSkipped++;
         return;
      }
   }
   double minimum = SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
   if((RiskReward == 0 && tick.bid <= signal[0].low) || tick.ask >= sl || sl - tick.ask < minimum ||
      (ExitMode == RESTING_TP && (tick.bid <= tp || tick.ask <= tp || tick.ask - tp < minimum)))
   {
      bracketSkipped++;
      return;
   }
   if(trade.Sell(Lots, _Symbol, 0, sl, tp, "Red M30 close") && Filled())
   {
      signalLow = signal[0].low;
      entries++;
   }
   else
   {
      rejected++;
      Print("Sell failed at ", TimeToString(tick.time), ": ", trade.ResultRetcodeDescription());
   }
}

void OnDeinit(const int reason)
{
   PrintFormat("Red close short: entries=%d zero-distance=%d invalid-bracket=%d rejected=%d",
               entries, zeroDistance, bracketSkipped, rejected);
}
