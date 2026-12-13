# RTL_GG_Independent for NinjaTrader 8

[Strategy source](RTL_GG_Independent.cs) · [MT5 reference and examples](../docs/baseline/rtl-gg-continuation/MT5.md) · [Portfolio research](../docs/baseline/rtl-gg-continuation/PORTFOLIOS.md)

One strategy manages two independent long entries on a single simulated account.
Each enabled signal gets one contract. With both enabled the maximum intended
position is **two contracts long**. No separate accounts or routing software are needed.

## First demo

1. Only `RTL_GG_Independent.cs` belongs under `Documents\NinjaTrader 8\bin\Custom\Strategies`.
   Keep the test harness outside NinjaTrader. In Control Center, open **New → NinjaScript Editor**
   and press **F5** to [compile the library](https://static.ninjatrader.com/support/helpGuides/nt8/how_do_i_resolve_ninjascript_p.htm).
2. Connect to streaming market data or Playback. Open a **30 Minute** chart of the active **MNQ**
   contract, set Trading hours to **CME US Index Futures ETH**, and load at least one previous
   session. The script also accepts NQ. The dollar figures below use MNQ.
3. Start flat, with no working orders or other strategies on that contract in the selected
   account. Open **New → NinjaScript Output** and the Control Center **Orders** tab.
4. Right-click the chart, select [Strategies](https://static.ninjatrader.com/support/helpGuides/nt8/running_a_ninjascript_strategy.htm),
   then add **RTL_GG_Independent** once. Choose **Sim101** for streaming data or **Playback101**
   for Playback. The guard checks the local simulator or Playback provider. A broker-hosted
   paper account can be refused. Leave both legs enabled, RTL exit R at 0.1, GG exit R at 1
   and the candle cap at 200 points. Check **Enabled** and click **OK**.
5. Look for the ready message in Output. The strategy waits for the first tick of a new M30 bar.
   Historical bars supply candle data only. Strategy Analyzer will produce no trades.

To end a test, let the strategy flatten, disable it and verify **Positions** and **Orders**.
Disabling a strategy with open trades can leave an account position. If the strategy halts,
check the simulator position, working orders, Output and Log before restarting. Avoid moving
orders by hand during a run.

## What to watch

| | RTL | GG |
|---|---|---|
| Signal candle | Red | Green |
| Entry | Buy stop-market at high | Buy stop-market at high |
| Protective stop | RTL signal low | GG signal low |
| Close threshold | Orange dashed line, 0.1R | Blue dashed line, 1R |
| Quantity | One contract | One contract |

**Both fills can coexist.** Check for two one-contract sell stops during an overlap.
The account shows a single net position. NT8 [ties each stop to its entry signal](https://static.ninjatrader.com/support/helpGuides/nt8/setstoploss.htm).
Each threshold uses its own actual fill plus the R multiple times the distance from that fill
to its signal low. A wick through a threshold does nothing. A qualifying completed M30 close
sends a [market exit for that entry](https://static.ninjatrader.com/support/helpGuides/nt8/exitlong.htm)
on the first tick of the next bar. That leg can arm again on a later bar while the other remains open.
The optional MT5 breakeven experiments are excluded. Both original stops stay in place.

A newer signal of the same colour replaces the unfilled buy stop after cancellation is confirmed.
An opposite candle or doji keeps it working. An invalid range cancels pending entries.
Set the candle cap to zero to disable the upper bound. A fill during cancellation keeps the original low.
A replacement skips a breakout that already traded during cancellation. Orders also skip when the ask
is missing or reaches the proposed buy stop. Output prints fills, stops, exact thresholds and skipped orders.

The ordinary window starts at 17:00 Chicago time on the preceding evening and ends at 15:30 Chicago
time, equivalent to 01:00 and 23:30 on the MT5 research clock. The strategy cancels entries and exits
on the first tick of the session's last M30 bar, including short holiday bars. Keep the NT8 trading
hours template current. Session-close handling also runs 30 seconds before the scheduled end as a
backup. An unexpected aggregate exit, rejected order or loss of protection can halt the strategy.

**Example from the MT5 export** · On May 2, 2025, GG entered at 09:30 Chicago time and stayed open
to the cutoff. RTL entered three times during that one GG trade. Look for the remaining stop to
stay at the same price when the other leg closes. An isolated control can be run by switching one
leg off before enabling.

## Verification on December 14, 2026

The standalone compile used NT8 8.1.9.0's stock assemblies and Roslyn. There were zero errors and
zero source warnings. The compiler also reported repeated framework reference binding warnings
from the installed assemblies. This check excludes other custom scripts on the machine.

The offline simulator compiled the same strategy with a small [test implementation of the NT8 callbacks](tests/Replay.cs).
It fed four ordered quotes per historical minute, with the MT5 calendar, zero spread and fills at
resting stop levels. The reference trades came from the native MT5 combined exports. Submission,
entry and exit times matched to the minute. Prices, initial stops, close thresholds, quantities,
exit reasons, gross and net results matched on every row. Each entry and exit cost $0.51 per contract.
The replay marked equity after each quote.

| Period | RTL | GG | Matched trades | Net | Max equity drawdown |
|---|---:|---:|---:|---:|---:|
| 2016–2019 | 8,347 | 6,388 | 14,735 | $1,936.30 | $4,708.66 |
| 2020 through December 4, 2026 | 14,324 | 11,499 | 25,823 | $59,628.04 | $7,002.39 |

**Native NT8 order handling remains untested.** The offline run models synchronous fills and the
reference calendar. NT8 uses its own ETH sessions, simulation timing, commissions, actual quotes and
stop-market fills. Differences are possible around contract rolls, gaps, spread, a fill at a bar boundary,
or holidays. The strategy uses the selected account's commission settings. It adds no synthetic fee.

Run these commands from the repository root on Windows.

```powershell
powershell.exe -NoProfile -File .\nt8\verify_compile.ps1
.\venv\Scripts\python.exe python\verify_nt8_independent.py --smoke-only
.\venv\Scripts\python.exe python\verify_nt8_independent.py
```

The smoke tests need no market data. They exercise startup restrictions, an ask at the trigger,
a slipped fill, replacement races, a late fill at cutoff, delayed protective stop cancellation
and a US/European daylight saving mismatch. The [full verification](../python/verify_nt8_independent.py)
also needs the [minute history](../docs/baseline/small-targets/RESULTS.md#reproduction)
and [early and recent MT5 trade exports](../docs/baseline/rtl-gg-continuation/MT5.md#reproducing-the-checks).
The build and replay outputs live in a temporary directory.
