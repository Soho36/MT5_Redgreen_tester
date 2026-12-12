# RTL split exits and the breakeven runner

Recorded December 11, 2026. From January 2020 through December 4, 2026, closing both MNQ contracts at 0.1R gave the highest net profit per dollar of realized drawdown (7.66). Holding both to 1R earned the most dollars ($60,007). Moving the runner's stop to entry after a 0.1R partial improved both profit and drawdown over keeping its original stop. The ranking changed in 2016–19.

## Results at $0.51 per side per contract

| Exit rule | Entries | Gross profit | Net profit | Max realized drawdown | Net / drawdown |
|---|---:|---:|---:|---:|---:|
| One contract at 0.1R | 14,324 | $41,660.00 | $27,049.52 | $3,532.99 | 7.66 |
| One contract at 1R | 10,764 | $40,983.00 | $30,003.72 | $7,329.43 | 4.09 |
| Both at 0.1R | 14,324 | $83,320.00 | $54,099.04 | $7,065.98 | 7.66 |
| 0.1R partial, runner to breakeven | 13,446 | $83,039.00 | $55,609.16 | $7,799.22 | 7.13 |
| 0.1R partial, runner at original stop | 10,764 | $69,949.50 | $47,990.94 | $10,665.36 | 4.50 |
| Both at 1R | 10,764 | $81,966.00 | $60,007.44 | $14,658.86 | 4.09 |

Each entry counts once regardless of size. Commission is $1.02 per contract round trip. Opening two contracts costs $1.02, and selling each costs $0.51, for $2.04 total. For the original-stop split, 10,764 entries cost $21,958.56. To reconstruct drawdown, start at zero, add realized profit on each exit, deduct $0.51 times the volume on every entry and exit, group cash flows at the same timestamp, and take the largest peak-to-trough drop in that balance.

**At half commission** ($0.255 per side), both at 0.1R still led on profit/drawdown (10.49) and earned $68,709.52 net. The breakeven split earned $69,324.08 with a ratio of 9.10. Both at 1R earned $70,986.72 with a ratio of 5.07. The original-stop split earned $58,970.22 with a ratio of 5.68.

**In 2016–19**, at $0.51 per side, both at 1R earned $9,203.32 and the original-stop split earned $2,921.82. The breakeven split lost $3,013.04 and both at 0.1R lost $3,781.88. These historical comparisons use the same one-minute OHLC fill model.

## Why the December 4 end date gave a different 0.1R result

MT5 excludes the selected end date. To include the December 4 session as in the main table, set **From 2020.01.01** and **To 2026.12.05**. The December 12 check reproduced the manual one-contract 0.1R report with **To 2026.12.04**. Both reports used 81,829 bars and 9,779,941 ticks, and both showed $3,110.50 maximum balance drawdown before fees.

| MT5 To date | Last session included | Entries | MT5 Total Net Profit before external fees | After $0.51 per side |
|---|---|---:|---:|---:|
| 2026.12.04 | December 3 | 14,314 | $41,917.50 | $27,317.22 |
| 2026.12.05 | December 4 | 14,324 | $41,660.00 | $27,049.52 |

The ten trades on December 4 lost $257.50 before fees and $267.70 after fees. Maximum realized drawdown after fees was $3,532.99 for both date ranges.

## What happened after the partial

Of 7,240 partial exits in the recent breakeven run, 5,123 runners (70.8%) exited under the breakeven rule. One had already returned to or below entry at the first executable quote. Breakeven refers to the entry price before commission.

Of those 5,123 runners, 4,171 had matching entries in the original-stop split. With the original stop, 2,268 eventually hit the signal low, 1,471 reached the 1R close target, and 432 exited at session flatten or fallback. Moving the stop also freed the strategy to enter again sooner. The breakeven split took 2,682 more entries than the original-stop split.

## Manual MT5 runs and verification

Use the netting Strategy Tester, `MNQcontDTBNT20261205`, M30, **1 minute OHLC**, `LotsPerLeg=1` and `MaxSignalPoints=200`. RTL buys the breakout of a red candle's high with its initial stop at the signal low. Each R target uses the original fill-to-stop distance. A qualifying M30 close triggers a sale at the next bar's first quote. The session flatten and early-close calendar apply to all variants.

| Exit rule | EnableSecondLeg | FirstExitR | RunnerExitR | MoveRunnerToBreakeven |
|---|---|---:|---:|---|
| One at 0.1R | false | 0.1 | ignored | ignored |
| One at 1R | false | 1.0 | ignored | ignored |
| Both at 0.1R | true | 0.1 | 0.1 | false |
| Split, breakeven | true | 0.1 | 1.0 | true |
| Split, original stop (EA defaults) | true | 0.1 | 1.0 | false |
| Both at 1R | true | 1.0 | 1.0 | false |

All three original manual MT5 runs matched the replay on entry count, gross profit and maximum gross balance drawdown. The recent breakeven run matched on entry and exit prices and minutes for all 13,446 entries and 26,892 contract exits. Switching the second leg off matched all 14,324 one-contract trades. Switching it back on reproduced the previous breakeven deal ledger byte for byte.

The December 12 native runs matched the replay on entry and exit minutes, prices and profit for all 10,764 single-contract 1R trades through December 4 and all 14,314 single-contract 0.1R trades through December 3. Their reports, inputs and deals are in `Reports/rtl_single_controls_20261212/`.

The earlier local run folders under `Reports/` are `small_targets_20261210`, `rtl_split_exit_20261210`, `rtl_split_breakeven_20261210` and `rtl_optional_runner_20261210`. The table above applies the stated per-side fee to fills. The earlier comparison CSVs use round-turn fee scenarios booked at exit. [Tester EA](../../../mt5/experts/RTL_split_exit.mq5) · [Split replay](../../../python/analyze_rtl_split_exit.py) · [Breakeven replay](../../../python/analyze_rtl_split_breakeven.py)
