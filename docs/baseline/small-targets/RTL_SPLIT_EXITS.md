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

## Sizing the runner before entry

December 17, 2026. The EA measures the distance from the planned buy stop to the signal low before placing each order. Two MNQ contracts risk $4 per point. If that gross loss exceeds the session allowance, only the 0.1R contract enters. Equality allows both. The 1R runner keeps the signal-low stop. A single-contract exit frees the next eligible signal to trade.

The [project's $50,000 Legacy model](../propfirm-legacy-mae/RESULTS.md) starts at $750. Once start-of-day profit reaches $2,600, the allowance becomes 30% of that profit rounded down to a $0.50 tick. The balance includes $0.51 per side and all retained trading profits. This test models position sizing only, with no payouts, account replacements or additional slippage.

| Native MT5 run, January 2020 through December 4, 2026 | Entries | One contract | Net | Max realized drawdown | Net / drawdown | Worst position after fees |
|---|---:|---:|---:|---:|---:|---:|
| Always split | 10,764 | 0 | $47,990.94 | $10,665.36 | 4.50 | −$789.04 |
| 30% with retained profits | 10,764 | 0 | $47,990.94 | $10,665.36 | 4.50 | −$789.04 |
| Fixed $750 allowance | 10,772 | 19 | $48,348.00 | $10,665.36 | 4.53 | −$749.04 |
| Fixed $450 allowance ($25,000 account) | 10,947 | 443 | $50,701.48 | $9,681.55 | 5.24 | −$452.04 |

With the 200-point signal cap, only stops wider than 187.5 points and at most 200 points can exceed $750. All 19 such control trades had a start-of-day allowance of at least $1,933.50 when carrying profits. The largest two-contract risk was $798. With a fixed $750 allowance, removing the 19 runners cost $339.12 net. Eight additional entries earned $696.18, bringing the improvement to $357.06.

**Fresh start sensitivity.** Starting with zero retained profit on November 2, 2026 gave 139 entries through December 4. On November 5 and 16, planned two-contract risks of $776 and $784 exceeded the $750 allowance. Both runners would have stopped out. Net rose from $1,434.94 to $2,216.98 over these dates. The two trades account for the full $782.04 difference.

### Fixed $450 per $25,000 account

The [independent RTL test](../rtl-gg-continuation/RTL_INDEPENDENT.md) lets a free leg enter again while the other stays open. Under the same $450 allowance, this raised net from $50,701.48 to $56,676.06. Maximum realized drawdown rose from $9,681.55 to $9,711.69.

The assumed $450 allowance permits two MNQ contracts through a 112.5-point stop. Above 112.5 points and through the 200-point signal cap, only the 0.1R leg enters. This happened on 443 of 10,947 entries (4.05%). Both trades at exactly 112.5 points took two contracts. One hit the original stop for a $450 gross loss and $452.04 after commission.

| Year | Always split, net | Fixed $750, net | Fixed $450, net | Single entries at $450 |
|---|---:|---:|---:|---:|
| 2020 | $8,620.16 | $8,479.14 | $10,060.80 | 41 |
| 2021 | −$275.06 | −$27.58 | −$521.60 | 18 |
| 2022 | $7,345.98 | $6,894.48 | $6,272.06 | 56 |
| 2023 | $4,901.94 | $4,901.94 | $4,963.42 | 15 |
| 2024 | $11,982.80 | $11,887.78 | $11,551.18 | 42 |
| 2025 | $8,644.52 | $9,555.04 | $6,831.62 | 106 |
| 2026 through Dec 4 | $6,770.60 | $6,657.20 | $11,544.00 | 165 |

Relative to always splitting, the $450 rule earned $2,062.86 less through 2025 and $4,773.40 more in 2026 through December 4. Over the whole sample, net fell by $3,814.50 on the 10,750 shared entries. Earlier exits allowed 197 additional entries worth $6,649.48 and displaced 14 entries worth $124.44, for a net gain of $2,710.54. Maximum realized drawdown fell by $983.81.

Three accounts copying identical fills and sizes would have $152,104.44 combined net and $29,044.65 combined maximum realized drawdown. Their losses occur together. The test continues trading through drawdowns and excludes account liquidation, resets and payouts.

### Reproducing the sizing runs

Use `EnableSecondLeg=true`, `FirstExitR=0.1`, `RunnerExitR=1.0`, `MoveRunnerToBreakeven=false`, `FeePerSide=0.51` and `MaxSignalPoints=200`. For the $25,000 run select `RunnerSizing=FIXED_450`. For the $50,000 runs select `FIXED_750` or `LEGACY_30_PERCENT`. The default split uses `ALWAYS_BOTH`. The fee input calculates the start-of-day allowance. The MT5 report shows profit before the external fee adjustment. The [verification script](../../../python/analyze_rtl_split_mae.py) uses the native deal exports in `Reports/rtl_split_mae_20261217/` and its `25k/` subfolder to check position sizes against the red candles and reconstruct the balances.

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
