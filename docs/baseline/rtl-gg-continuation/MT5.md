# RTL 0.1R + GG 1R in the MT5 Strategy Tester

[Run this pair in NinjaTrader 8 simulation](../../../nt8/README.md)

December 13, 2026 · [EA source](../../../mt5/experts/RTL_GG_Independent.mq5) · [Input preset](RTL_GG_Independent.set) · [Portfolio comparison](PORTFOLIOS.md)

## First manual run

1. Open Strategy Tester with **Ctrl+R**. Choose **Single** and
   **CodexResearch → RTL_GG_Independent**. If the EA is missing, refresh Expert
   Advisors in Navigator. Use a netting tester account.
2. Select **MNQcontDTBNT20261205**, **M30**, **1 minute OHLC**, no execution
   delay, USD 50,000 deposit and 1:100 leverage. Leave optimization off.
3. In Inputs, use **Reset** for the defaults. Both strategies start enabled,
   one contract each. Keep the 200-point cap and $0.51 per side.
4. For a short run, enable **Visual mode** and set **From 2025.05.02** and
   **To 2025.05.03**. Slow down near 17:30 chart time. For a fast full run,
   disable Visual mode and use the dates in the table below. MT5 excludes the To date.
5. Check the last two EA summary lines in **Journal**. They report the per-leg
   counts and gross profit, then estimated combined net profit, maximum equity
   drawdown and net/DD. The custom **OnTester result** is net/DD.

The visual panel shows pending orders, active entries, stops, completed trade counts
and estimated profit including open trades. A dashed **orange** line marks the RTL
close threshold and a **blue** line marks GG's. A wick through a line leaves the
position open. A qualifying M30 close leads to a sale at the next bar's first bid.

### Two examples from the native trade export

- **May 2, 2025.** GG buys at 20,180.25 at 17:30 and stays open until the 23:30
  flatten. During that one GG position, RTL enters three times. Its first trade
  reaches its close target, the second stops out and the third flattens with GG.
- **May 20, 2025.** RTL buys at 21,440 at 07:53 and takes its 0.1R exit at
  21,446.25 at 08:00. GG enters separately at 21,452 at 08:02. The next candle
  trades through GG's threshold but closes below it. GG stops out at 21,426 at
  08:58. Later, both strategies exit together at 10:30.

## What to change

| Input | Default | Effect |
|---|---:|---|
| `EnableRTL`, `EnableGG` | Both true | Switch either strategy off for an isolated control. At least one must remain enabled. |
| `SecondLegUsesRed` | false | Set true to run [two independent RTL legs](RTL_INDEPENDENT.md). The GG inputs then control the second RTL leg. Leave the linked GG stop off. |
| `SharedRiskUSD` | 0 | With two red signals and a USD account, cap combined entry-to-stop risk including pending orders. Zero disables the limit. [Load the $450 preset](RTL_Independent_450.set). |
| `RTLLots`, `GGLots` | 1 each | Independent sizes. The maximum exposure is the sum of enabled sizes. |
| `RTLExitR`, `GGExitR` | 0.1, 1.0 | A close must reach fill + R multiple × (fill − signal low). Set both to 1.0 to compare the two 1R strategies. |
| `RTLBeTriggerR`, `GGBeTriggerR` | 0, 0 | Zero leaves the original stop in place. A positive trigger must be below that leg's exit threshold. At a qualifying M30 close, move only its stop to its own fill. [Examples and results](BREAKEVEN.md) |
| `GGBeOnRTLProfit` | false | Move an already profitable GG leg to entry when RTL sells at a profitable target. Enable both legs and leave `GGBeTriggerR=0`. [Linked test](LINKED_BE.md) |
| `MaxSignalPoints` | 200 | Maximum signal candle range in NQ price points. Zero disables the cap. |
| `FeePerSide` | 0.51 | Per contract at entry and exit. Use 0.76 for the one-tick round-trip cost stress on MNQ and 1.01 for a full tick on each side. This changes only the EA estimates and custom score. |
| `ShowVisuals` | true | Draw the thresholds and panel in a visual test. |
| `TradeExport` | Empty | Optional TSV filename in the terminal's shared Common/Files folder. Choose a new name for each run to preserve past exports. |

If Journal shows *RTL needs a positive R and a valid contract quantity* as soon as
the test starts, the size or the R multiple is invalid and nothing trades. Five
manual runs stopped this way with 0.1 in `RTLLots` and 1 in `RTLExitR`. For the
early exit, 0.1 goes in `RTLExitR`. A size of 0.1 contracts is not valid on this
symbol.

For a **breakeven** test, keep the default exits and set **GG move stop to
entry at M30 close in R** to `0.5`. Leave RTL's trigger at zero. The panel
marks a moved stop with **(BE)**. The Journal adds the number of moves, fills
of those stops and immediate exits at or below entry. A move alone sells
nothing. An exit at entry still costs $1.02 per contract at the default fee.
The [historical comparison](BREAKEVEN.md) favors leaving both triggers off
for this pair.

For the [linked stop](LINKED_BE.md#manual-mt5-check), reset to defaults and
turn on **GG to BE on profitable RTL target if GG is in profit**. The rule
uses the configured RTL target (0.1R here). It checks the actual RTL sale
and GG's bid against their own fills before fees. GG must already be open
and above entry at that quote. Its own target takes priority.

## How the two strategies coexist

RTL trades red candle highs and GG trades green candle highs. Each has one entry
slot. A same-colour signal replaces that strategy's unfilled order. Opposite
candles and dojis leave it working. An invalid range or session cutoff cancels
unfilled orders. Opening quotes can trigger existing orders before the new candle
is evaluated. New entries start at 01:00 chart time. Positions flatten at 23:30,
at a scheduled [early close](../../../mt5/experts/early_closes.mqh) or on the
first quote of the next date if the cutoff was missing.

A netting account shows a single combined position. The EA tracks each fill by
ticket and places separate **sell stops** at the two signal lows. A target exit
cancels only that leg's stop and sells its own quantity. Seeing a zero in the
position's shared SL field is expected. Check the individual stop orders. A free
leg may re-enter while the other stays open. Entries remain independent even
when the optional linked stop is enabled.

The EA runs only in the M30 netting Strategy Tester. It rejects live charts and
hedging accounts. It assumes a fixed tick value and full fills. The historical
calendar and clock are those of this project's futures symbol.

## Verified native results

| Strategies | From → To (exclusive) | RTL / GG trades | MT5 Total Net Profit | MT5 maximum equity DD | EA net after fees | EA max equity DD after fees | Net / DD |
|---|---|---:|---:|---:|---:|---:|---:|
| RTL 0.1R + GG 1R | 2016.01.01 → 2020.01.01 | 8,347 / 6,388 | $16,967.37 | $3,100.89 | $1,936.30 | $4,708.66 | 0.41 |
| RTL 0.1R + GG 1R | 2020.01.01 → 2026.12.05 | 14,324 / 11,499 | $85,969.96 | $6,527.00 | $59,628.04 | $7,002.39 | 8.52 |
| RTL 1R + GG 1R | 2020.01.01 → 2026.12.05 | 10,764 / 11,499 | $85,291.69 | $10,542.95 | $62,582.24 | $11,986.30 | 5.22 |
| RTL 0.1R only | 2020.01.01 → 2026.12.05 | 14,324 / 0 | $41,660.00 | $3,195.50 | $27,049.52 | $3,635.50 | 7.44 |
| RTL 1R only | 2020.01.01 → 2026.12.05 | 10,764 / 0 | $40,983.00 | Not saved | $30,003.72 | $7,562.52 | 3.97 |
| GG 1R only | 2020.01.01 → 2026.12.05 | 0 / 11,499 | $44,307.50 | $6,092.00 | $32,578.52 | $6,638.02 | 4.91 |

The RTL 1R rows use `RTLExitR=1`, and each "only" row switches the other
strategy off. Both RTL 1R runs were manual. Their EA figures match the
[portfolio replay](PORTFOLIOS.md) to the cent, as do two manual repeats of the
recent RTL 0.1R + GG 1R run and one of RTL 0.1R alone. The RTL 1R-only report
was not saved, so its profit is the final balance minus the deposit. MT5's
report figures are before fees. Compare pairs on the EA columns: since 2020,
RTL 0.1R + GG 1R earned $2,954.20 less than RTL 1R + GG 1R after fees, with
$4,983.91 less drawdown.

MT5's report on this custom symbol has no external commission. Its netted
position uses averaged entries, so individual MT5 deal profits can differ from
the profit on the corresponding RTL or GG entry. The EA uses each leg's own
fill and marks open trades to bid every quote. For RTL 0.1R + GG 1R, the leg
totals before fees were $16,966.00 and $85,967.50. At each return to flat, the incremental rounding
difference was at most one cent. These differences accumulated to $1.37 and
$2.46. For the recent run, subtract 25,823 × $1.02 from $85,967.50 to get
$59,628.04. The journal's estimate already includes those fees. For RTL 1R + GG
1R, MT5 reported $1.19 more profit than the legs' $85,290.50 before fees, and
equity and balance drawdowns 5 and 6 cents below the replay's $10,543.00 and
$10,295.50. Single-strategy reports match the replay exactly.

All 40,558 combined trades matched the individual replay lists on submission,
entry and exit minute, fill, stop, threshold, exit price, reason and gross
profit. Generated seconds sometimes differ within a minute. The recent standalone
native controls reproduced every row of their respective combined exports,
including seconds. All five automated runs used nonvisual mode. The chart
display and live execution have not been tested.

## Reproducing the checks

Compile the source with `early_closes.mqh` beside it. Use the existing
[small-target reference ledgers](../small-targets/RESULTS.md#reproduction).
The [verification script](../../../python/verify_rtl_gg_independent.py) reads
local files from `Reports/rtl_gg_independent_20261213/`. The filename prefix
is `rtl_gg_pair_20261213_`. Save each UTF-16 MT5 report as `<prefix><tag>.htm`
and copy the matching `<prefix><tag>_trades.tsv` from Common/Files.

- `early` and `recent` use the dates above and both legs.
- `rtl_only` and `gg_only` use the recent dates and just the named leg.
- `default` repeats the recent combined test. Only its HTML report is needed.

```powershell
.\venv\Scripts\python.exe python\verify_rtl_gg_independent.py
```

The [portfolio script](../../../python/analyze_rtl_gg_portfolios.py) also checks
the manual runs when their files are in the same folder. `tester_log_summary.txt`
is an excerpt of that day's tester log with each run's inputs and the EA's
closing lines. MT5 reports saved as `RTL_GG_ind_*.xlsx` supply MT5's own profit,
drawdowns and OnTester result. The script names each run's strategies from its
trade counts or report inputs and compares every figure with the replay.

The tester log shows the `default` run with the GG-only export name, although its
settings file left `TradeExport` empty. The tester filled in the last value used.
No export changed: the saved GG-only file still holds only its 11,499 GG trades.
Give each automated run its own export name.
