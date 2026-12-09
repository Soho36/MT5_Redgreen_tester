# PropFirm Legacy 30% MAE on the RTL and GG baselines

December 3, 2026. Each unfiltered M30 strategy traded one MNQ equivalent on its own account. The NQ minute history spans June 7, 2010 through November 13, 2026. Retaining all trading profits produced zero MAE exits in 26,054 RTL trades and 26,715 GG trades. Keeping 30% throughout or using the optional 50% tier gave identical trades.

## Effect of the account's starting profit

Each cell gives the change in full-history net relative to the original strategy, followed by the number of MAE stop exits. RTL originally earned $32,462.80 and GG earned $36,021.75 after $1.05 per round trip.

| How start-of-day profit was modeled | RTL | GG |
|---|---:|---:|
| Carry profit from June 2010 | $0.00 (0) | $0.00 (0) |
| Start each research period with zero profit | +$115.45 (2) | +$251.50 (2) |
| Start each calendar month with zero profit | +$115.45 (2) | +$314.50 (4) |
| Hold the allowance at $750 every session | +$168.45 (3) | +$314.50 (4) |

Maximum full-history closed-trade drawdown was $8,802.95 for RTL and $6,344.80 for GG in every scenario. For reset scenarios, these drawdowns and net figures accumulate strategy returns across all periods. Only the profit used to set the MAE allowance resets. The test isolates open-trade MAE and continues trading through other drawdowns. It excludes payouts, trailing-account liquidation, replacement fees and slippage. It therefore measures strategy P&L rather than funded-account survival or cash withdrawn.

Starting January 2020 with zero profit and carrying gains through September 2026, RTL earned $38,399.95 and GG $39,315.45, identical to the controls. Starting again November 2, both strategies hit the $750 stop on November 5 and 10. Through November 13, RTL net rose from $357.25 to $472.70, and GG from $319.35 to $570.85. RTL saved $504.50 on the two original trades. Its earlier exit on November 5 opened another trade that lost $389.05. GG took the same 63 trades.

## Rule and execution

On the $50,000 Legacy trailing account, the study uses a $750 gross open-loss allowance below $2,600 start-of-day profit. At or above $2,600 it uses 30% of start-of-day profit. In the graduated scenario it uses 50% when the preceding session closes with at least $5,200 profit. The rate is reassessed each session. The start-of-day balance includes round-trip costs from completed trades. Each allowance rounds down to the nearest $0.50 MNQ tick. PropFirm describes discretion for temporary exceedances. The replay implements an immediately protective stop at the allowable loss. PropFirm Legacy MAE rule (firm help-center page)

The protective stop is the tighter of the original stop and the MAE stop. The original signal risk determines the 1R close-confirmed profit exit. The minute OHLC model fills stops at their level. A $750 gross stop therefore realizes a $751.05 net loss after costs. With one open position per account and no overnight positions in either control, a session can first diverge only on an original trade whose stop distance exceeds the session allowance. The replay checks every such session against the uncapped archive, then reruns its full order sequence with the tighter stop. The previous session supplies signal warm-up.

Over the full sample, only 4 RTL and 10 GG positions had more than $750 of original risk. Intratrade price paths show that 3 RTL and 4 GG positions actually exceeded $750 on the original baseline. The worst RTL excursion was $1,189.50 on November 5, 2026. The retained-profit account began that day at $32,700.65 profit, giving it a $9,810 tick-rounded allowance even at 30%.

## Reproduction

Run `python/compare_propfirm_legacy_mae.py` with the project interpreter. Outputs are in `Reports/propfirm_legacy_mae_20261203/`. The comparison table includes each original research period, full net, drawdown, worst trade, trade count and MAE exits. The other tables record individual stop events and open-trade excursions for the wide-risk trades. All period controls matched the archived baseline summaries, and all 34,237 control fills in the 2016 through September 2026 native MT5 reference matched in prices and times to the minute. The 4 focused MAE tests and 26 existing engine and intrabar-execution tests passed.
