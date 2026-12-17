# Independent RTL entries on one or two accounts

December 17, 2026 · [Tester EA](../../../mt5/experts/RTL_GG_Independent.mq5) · [Shared $450 preset](RTL_Independent_450.set) · [Original split](../small-targets/RTL_SPLIT_EXITS.md#sizing-the-runner-before-entry)

**Allowing re-entry added $5,974.58 on one $25,000 account.** The 0.1R leg
entered 3,248 times while a 1R trade was already open. Maximum equity drawdown
rose $30.94. Giving each leg a separate $25,000 account added another $377.18
and reduced combined equity drawdown by $97.34.

## January 2020 through December 4, 2026

Each setup trades at most two MNQ contracts in total. Net and both drawdowns
include $0.51 per side per contract. The ratio uses equity marked at each
modeled quote. Realized drawdown uses only cash flows at fills.

| Setup | 0.1R / 1R trades | Net | Max equity DD | Net / equity DD | Max realized DD | Peak combined stop risk |
|---|---:|---:|---:|---:|---:|---:|
| One $25k, original split, $450 | 10,947 / 10,504 | $50,701.48 | $9,775.53 | 5.19 | $9,681.55 | $450 |
| One $25k, independent, $450 | 14,319 / 10,553 | $56,676.06 | $9,806.47 | 5.78 | $9,711.69 | $450 |
| Two $25k, one leg each, $450 each | 14,324 / 10,764 | $57,053.24 | $9,709.13 | 5.88 | $9,517.84 | $798 |
| One $50k, original split, $750 | 10,772 / 10,753 | $48,348.00 | $10,778.34 | 4.49 | $10,665.36 | $748 |
| One $50k, independent, $750 | 14,324 / 10,754 | $57,528.94 | $9,709.13 | 5.93 | $9,517.84 | $748 |

Two accounts simplify order management. Each can use a single entry and stop.
The [individual runs](PORTFOLIOS.md) earned $27,049.52 with $3,635.50 equity
drawdown at 0.1R and $30,003.72 with $7,562.52 drawdown at 1R. The combined
drawdown uses synchronized equity curves. Each account bears its own losses.
The 200-point cap limits one MNQ to $400 planned risk, so neither separate
$450 limit binds. Together they can take more risk than one shared account.

The small overall difference varied by year. The separate accounts led by
$3,567.46 through 2025. In 2026 through December 4 the shared $450 setup earned
$10,252.64 against $7,062.36 separately. In the 2016–19 replay the shared
$450 setup earned $2,833.26 with $4,963.84 equity drawdown. Separate accounts
and the shared $750 setup each earned $2,710.72 with $5,086.38 drawdown.

## How re-entry works

Both legs buy red candle highs and keep their original signal lows as stops.
Each target uses that leg's own fill. A qualifying M30 close exits at the first
quote of the next bar. Either free leg can take the next eligible signal. The
original split waits until the entire position closes.

Before submitting a buy stop, add up the dollars at risk on open and pending
legs. For each MNQ contract use $2 times the distance from its own fill or
planned entry to its stop. On a new red candle, cancel the orders it replaces
before reserving risk again. Give 0.1R priority if both are free. Equality
passes. A rejected leg waits for a new signal. On a netting account the EA
tracks separate sell stops by ticket even though MT5 shows one average entry.

**Example from November 10, 2026.** Both legs bought at 27,962 with a stop at
27,869. The fast leg exited at 07:30. With $186 reserved for the runner, a
new order at 27,993.25 with a stop at 27,927.25 added $132. The $318 total
fit, and the fast leg traded again from 09:45 to 11:00. At 11:30, the next
order needed $304. The $490 total exceeded the limit and the EA skipped it.
The runner kept its original stop until it filled at 15:15.

**What the $450 filter changed relative to separate accounts**

- Of 27 rejected fast orders with a runner open, six filled in the separate
  run for $115.38 net. One later fast trade unique to the shared run earned
  $74.48. The fast leg therefore gave up $40.90.
- The filter rejected 1,791 runner submissions alongside a new fast order and
  99 with a fast trade already open. Many orders never triggered. The separate
  run had 439 unique runner trades worth $3,813.72. The shared run had 228
  worth $3,477.44. The runner accounted for the other $336.28.
- Fast entries with an existing runner fell from 3,422 to 3,248. Many of
  those signals still traded with no runner open.

These are gross entry-to-stop limits before fees. They give no credit for
open profits and do not measure the decline from current marked equity.
Commission, gaps and slippage can increase realized losses. The test assumes
full fills, no additional slippage and uninterrupted trading. It does not
simulate account closures, trailing loss limits, resets or payouts.

## Reproduce the comparison

Use the [netting Strategy Tester](MT5.md) on `MNQcontDTBNT20261205`, M30,
1 minute OHLC, no delay, 2020.01.01 to 2026.12.05 exclusive. Load the
[$450 preset](RTL_Independent_450.set) with USD 25,000. It enables both legs,
sets `SecondLegUsesRed=true`, `SharedRiskUSD=450`, one contract each,
`RTLExitR=0.1`, `GGExitR=1.0`, 200 points, $0.51 and all breakeven options off.
The second leg appears as RTL2. For USD 50,000 set the limit to 750. For the
separate-account comparison set it to zero or run each leg alone. Use the EA
Journal for after-fee results. The legacy defaults still trade RTL plus GG.

The [verification script](../../../python/analyze_rtl_independent_mae.py)
replays the minute bars and checks all three independent exports against MT5
and the net/DD scores. The unrestricted pair matched both standalone MT5
controls on every fill price and second. Both original split replays matched
their native deal minutes, prices and sizes. The default RTL plus GG export
matched the prior 25,823 trades. The 2016–19 risk comparison uses Python only.

Run `python python/analyze_rtl_independent_mae.py` with the existing small-target
and split study files. Under `Reports/rtl_independent_mae_20261217/` use the
prefix `rtl_independent_mae_20261217_` and tags `0`, `450`, `750` for the
native `.htm` reports and `_trades.tsv` exports. Tag the default pair export
`gg`. Outputs include `comparison.csv`, `yearly.csv` and the rejected orders
for each shared limit.
