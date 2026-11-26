// Called on a new bar after the normal session and 1R exit checks.
void TryRetestAdd(datetime now)
{
   if(g_addAttempted || !g_initialSet || !PositionSelect(_Symbol)) return;
   datetime breakout = g_entryTime - g_entryTime % 1800;
   if(now != breakout+3600 || breakout/86400 != now/86400) return;
   g_addAttempted = true;
   if(iTime(_Symbol,_Period,1) != breakout+1800 || !IsTradeWindow(now)) return;
   double close = iClose(_Symbol,_Period,1);
   double target = g_initialEntry+RiskReward*g_initialRisk;
   if(close <= g_initialEntry || close >= target) return;
   if(VetoTargetTouch && iHigh(_Symbol,_Period,1) >= target) return;
   g_addLimit = g_initialEntry;
   double stop = g_initialEntry-g_initialRisk;
   if(SymbolInfoDouble(_Symbol,SYMBOL_ASK) <= g_addLimit)
   {
      g_addSkipped++;
      g_addStatus = 2;
      return;
   }
   SubmitRetestLimit(stop);
}
