# A fresh RTL breakout on the original account

From 2020 through September 2026, 259 of 10,501 original RTL positions acquired the second contract (2.47%). The add earned $741.05 after its own costs, or $2.86 per fill. Combined net rose 1.93% and maximum closed-position drawdown rose 6.42%. Net profit per dollar of drawdown went from 6.64 to 6.36. The add contributed $739.20 in 2025 and lost $634.15 in January–September 2026.

| Period | Original positions | Adds | Add net | Baseline net | Combined net | Baseline max DD | Combined max DD |
|---|---:|---:|---:|---:|---:|---:|---:|
| June 2010–2015 | 9,164 | 176 | −$115.80 | −$7,496.20 | −$7,612.00 | $8,254.05 | $8,378.15 |
| 2016–2019 | 6,167 | 180 | +$98.50 | $4,416.65 | $4,515.15 | $2,175.90 | $2,138.50 |
| 2020–Sep 2026 | 10,501 | 259 | +$741.05 | $38,399.95 | $39,141.00 | $5,781.15 | $6,152.50 |
| Full period | 25,832 | 615 | +$723.75 | $35,320.40 | $36,044.15 | $8,802.95 | $8,972.65 |

The account router and the same-account add both allow portfolio exposure to increase while an existing trade is open. Under staggering, each admitted order is a standalone trade with its own exit schedule. Under this rule, the new red low must be above the first entry, risk must fit below its original target, and a surviving add exits with its parent. In the recent period, 151 of the 259 adds reached their own protective stop.

## Rules fixed before the replay

Keep the unfiltered M30 RTL parent. While it is open, a fresh completed red candle whose entire bar began at or after the parent's fill may arm one additional buy stop at its high. Its low must be strictly above the parent entry and its high strictly below the parent's 1R target. Require the add's high-minus-low risk to fit within the distance from its high to the parent's target. Each new red candle replaces a pending add, including cancellation when the replacement fails the checks. Green and doji candles leave a working order in place. Skip already-crossed entries. Apply the usual session and early-close rules.

Use the same MT5 netting account, one contract per leg, and at most one filled add per parent. The add has a one-contract stop at its own signal low. The original contract keeps its original stop. The parent's 1R close-based exit and session exit close any remaining volume. Deduct $1.05 per completed contract at $2 per point. Compare the base leg trade by trade with the archived native one-contract run. Report incremental P&L and drawdown across the established historical periods. This test does not allocate orders among prop accounts.

## Execution and verification

Native MT5 M1 OHLC model on continuous NQ with MNQ-equivalent sizing. On a two-contract fill, the tester EA replaces the net position's single stop field with two one-contract sell stops at the original and new signal lows. It cancels outstanding orders before a discretionary exit. Recorded position volume stayed between zero and two, and every position ended flat. Native netting can attribute a partial exit to the averaged entry price. The analysis reconstructs each leg from actual fill and exit prices and reconciles their sum against broker P&L for every position.

The compile produced zero errors and warnings, and the run recorded zero failed order operations. All 25,833 original entries and exits, including one October 1 parent outside the reported periods, matched the frozen native baseline to the second and price. Independent minute replay reproduced all 1,098 add submissions in aggregate and all 615 fills by parent, entry minute, exit minute and prices. Full-period drawdown uses aggregate after-cost realized P&L at the end of each parent position. Intratrade equity, prop-account trailing floors, and payouts are outside this comparison.

[Entry and stop handling](../../../mt5/experts/rtl_fresh_signal_add.mqh) · [Native runner](../../../python/run_rtl_fresh_signal_add.py) · [Independent replay](../../../python/analyze_rtl_fresh_signal_add.py) · [Period comparison](../../../Reports/rtl_fresh_signal_add_20261126/comparison.csv)
