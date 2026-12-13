# RTL and GG merge tests

December 13, 2026. Recorded before checking the October split on ES, YM and RTY or
replaying the two new NQ rules. The independent portfolios and the NQ comparison at
submission and fill had already been seen. The NQ history has been used repeatedly.

## 1. Does the October observation travel?

Use the October 23 native long M30 1R baselines without a candle cap. Use the existing
primary periods, January 2016 through September 2026 for ES and YM and January 2018
through September 2026 for RTY. Within each market, classify every filled GG trade
by whether an independent RTL position was open at the GG entry timestamp.
Include simultaneous entries, exclude RTL exits at that timestamp. Compare mean
gross R per GG trade inside and outside RTL. Each R uses GG's own entry to initial
stop distance. The screen passes if the difference is positive in at least two of
the three markets, using one pooled difference per market. Show 95% intervals
resampling whole calendar months jointly across the two groups (20,000 draws,
seed 42). Also show the difference at order submission for context. Shared market
shocks and prior research on these histories limit the strength of the screen.

## 2. Can either rule beat the independent two-contract portfolio?

After the cross-market screen, report both NQ replays regardless of its result.
Use the [small-target replay](../small-targets/RESULTS.md), M30, a 200-point
candle cap, standard hours and early closes. Use the same one-minute OHLC quotes
and execution order. At every quote, execute protective stops and resting orders
before making new decisions. Check close targets on the first quote of a new bar.

- **Gated GG.** Run one RTL 1R contract unchanged. Submit a GG 1R order only
  while RTL is long. Cancel an unfilled GG order when RTL exits, after checking
  that quote for a fill. A filled GG manages its own exit. No delayed entry on a
  signal skipped while RTL was flat.
- **Hand-off.** Start in RTL mode at 0.1R. On a target exit, if the just-completed
  candle is green and passes the normal checks, place one GG 1R buy stop from
  that candle. Include a close that cleared both RTL targets. No hand-off after
  a stop or flatten. Allow this single GG order its normal lifetime, including
  across red candles. A new green signal cancels the offer without replacing it.
  While waiting or in GG, skip RTL signals. On cancellation or GG exit, return to
  ordinary RTL with no catch-up trades. There is only one position at a time.
  Use two identical contracts on that position to match the maximum size. Scaling
  both net and drawdown by two leaves their ratio unchanged.

Compare each rule against one RTL 1R plus one GG 1R, with each strategy free to
re-enter independently. The pass criterion is strictly higher net profit divided
by maximum joint equity drawdown in **both** 2016–19 and 2020 through December 4,
2026, at **both** cost levels. Charge $0.51 per side per MNQ, then stress with
one extra $0.50 tick per round trip split equally between sides. Hold fills fixed.
Start flat in each period. Include unrealized gains and losses at every modeled
quote and both commissions on each round trip. Compare exposure at the same
two-contract maximum, with no attempt to equalize time in the market.
