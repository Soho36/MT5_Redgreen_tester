# Scale in after the red high holds

The bounce-confirmed add lost money after costs in all three periods. From 2020 through September 2026, it earned $368.00 before costs on 943 adds. Round-trip costs totaled $990.15, leaving a $622.15 loss. Combined net fell from $38,399.95 to $37,777.80 and maximum closed-position drawdown fell by $47.20.

| Period | Adds | Add net | Baseline net | Combined net | Baseline max drawdown | Combined max drawdown |
|---|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | 550 | −$490.00 | −$7,496.20 | −$7,986.20 | $8,254.05 | $8,722.65 |
| 2016–2019 | 501 | −$70.05 | $4,416.65 | $4,346.60 | $2,175.90 | $2,292.10 |
| 2020–Sep 2026 | 943 | −$622.15 | $38,399.95 | $37,777.80 | $5,781.15 | $5,733.95 |
| Full period | 1,994 | −$1,182.20 | $35,320.40 | $34,138.20 | $8,802.95 | $9,641.80 |

In the recent period, 3,463 parent trades passed the initial confirmation. Of those, 1,509 had an actionable later touch and close back above the level. The opening-price and risk checks ruled out 566, leaving 943 buys. The independent retest stop closed 696 adds (73.8%) for a combined $24,280.80 loss after costs. The other 247 exited with the original position and earned $23,658.65. In 252 of those 696 stop-outs the original contract eventually finished profitable.

Over the same recent period, the [earlier buy limit at the original high](RESULTS.md) added $7,135.75 and took combined drawdown to $7,436.15. That comparison changes entry price, eligibility and stop placement together. It measures the two complete rules.

## Rule fixed before the run

Keep the original unfiltered RTL contract. Let H be the original signal red high and T its baseline 1R target. The M30 candle immediately following the original fill candle must close strictly above H and below T. While the original position remains open, watch for the first later M30 candle with a low at or below H and a close strictly above H. A candle of either colour qualifies. The confirmation candle and the retest candle must be distinct. The retest is actionable on the first quote of the next scheduled M30 slot, within the same session and before the usual cutoff.

Buy one additional MNQ equivalent at the opening ask. Set its protective stop one tick below the retest low. Skip the add if the stop is already breached at the opening bid, the ask is at or above T, or the add's entry-to-stop distance exceeds its remaining distance to T. Equality passes the reward-to-risk check. The first actionable retest uses up the opportunity, including when skipped. An add that stops out cannot re-enter. Any surviving add closes when the original RTL trade exits, including normal close-based target and session exits.

Use the archived native first-contract trade schedule and execute the add separately in the native MT5 tester to give it an independent broker stop. The add sees parent entries and exits only when their timestamps arrive. Charge $1.05 per filled contract, at $2 per point. Compare the same periods and closed-position drawdown definition as the earlier limit-at-the-high study. Independently rebuild the setup, opening fill, stop and exit against historical minutes.

## Verification

The native tester read 25,833 archived baseline positions, including one October 1 position outside the reported periods. The compiled research EA completed with zero trade failures. An independent replay from historical M1 OHLC reproduced all 7,839 confirmations, 1,386 skipped opening entries and 1,994 fills. Every entry minute, entry price, stop, exit minute, exit price and stop-exit classification matched the native report. Surviving adds matched their original position's exit timestamp to the second. The add-only native gross of $911.50 reconciled to the sum of its deals. Drawdown measured at individual realized exits also matched the closed-position drawdown in each reported period. The data model uses generated intraminute quotes and a one-tick spread.

[Native EA](../../../mt5/experts/RTL_reclaim_add.mq5) · [Runner](../../../python/run_rtl_reclaim_add.py) · [Verification](../../../python/analyze_rtl_reclaim_add.py) · [Period comparison](../../../Reports/rtl_reclaim_add_20261126/comparison.csv) · [Verified add ledger](../../../Reports/rtl_reclaim_add_20261126/verified_adds.csv)
