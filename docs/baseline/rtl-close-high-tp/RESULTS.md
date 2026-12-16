# RTL take-profit at the qualifying candle’s high

**With the original stop, keep the close exit.** From 2020 through December 4, 2026, waiting for the
high reduced net profit by $4,228.32 at 0.1R and $7,249.52 at 1R. Each variant
trailed its control in five of those seven years. Both improved in 2016–19.
The [breakeven follow-up](#moving-the-stop-when-the-tp-is-placed) improved
0.1R results when a touch filled the limit. The advantage was sensitive to fills.

## Order rule

On the first completed M30 candle whose close reaches entry plus the chosen
multiple of initial risk, submit a sell limit at that candle’s high. The first
quote of the next bar is the decision point for both exits. The baseline sells
there. If that quote is already at or above the high, the new order fills there
too. Otherwise the limit stays fixed and fills at its price on the first
subsequent touch. The triggering candle’s earlier high cannot fill the order.

The original stop, 200-point signal cap, trading hours, early closes and session
flatten remain in effect. Resting orders execute before the next bar decision.
A waiting position blocks fresh entries. Each run replays all signals from flat
with one MNQ and $0.51 per side. Maximum drawdown includes open equity on the
modeled one-minute OHLC path.

## Results

| Period | Threshold | Exit | Trades | Net | Max equity drawdown | Net / DD |
|---|---|---|---:|---:|---:|---:|
| 2016–19 | 0.1R | Close | 8,347 | −$1,890.94 | $4,356.48 | −0.43 |
| 2016–19 | 0.1R | High | 7,536 | $344.28 | $2,562.16 | 0.13 |
| 2016–19 | 1R | Close | 6,167 | $4,601.66 | $2,342.76 | 1.96 |
| 2016–19 | 1R | High | 5,727 | $5,263.46 | $2,267.56 | 2.32 |
| 2020–Dec 4, 2026 | 0.1R | Close | 14,324 | $27,049.52 | $3,635.50 | 7.44 |
| 2020–Dec 4, 2026 | 0.1R | High | 13,090 | $22,821.20 | $6,156.98 | 3.71 |
| 2020–Dec 4, 2026 | 1R | Close | 10,764 | $30,003.72 | $7,562.52 | 3.97 |
| 2020–Dec 4, 2026 | 1R | High | 10,115 | $22,754.20 | $11,079.46 | 2.05 |

Over the full 2016–December 4, 2026 period, net fell from $25,158.58 to
$23,165.48 at 0.1R and from $34,605.38 to $28,017.66 at 1R.

## Why waiting cost money from 2020 onward

Of 8,363 orders at 0.1R, 7,125 filled (85.2%), 1,082 hit the stop and 156
closed at session end. At 1R, 3,362 of 3,802 filled (88.4%), 354 hit the stop
and 86 closed at session end. Immediate fills accounted for 153 and 62 orders,
respectively.

The table pairs trades by submission, entry time, fill and stop. The first
three rows show the change versus closing immediately on matching entries.
The last two before the total capture changes to which signals traded.

| Contribution to net change | 0.1R | 1R |
|---|---:|---:|
| High TP filled | +$107,990.00 | +$53,881.50 |
| Original stop hit after confirmation | −$104,626.50 | −$53,591.00 |
| Session ended while waiting | −$6,033.00 | −$5,396.50 |
| Newly available entries | +$687.30 | +$1,236.08 |
| Baseline entries skipped | −$2,246.12 | −$3,379.60 |
| **Total** | **−$4,228.32** | **−$7,249.52** |

The stop reversals alone consumed almost all of the extra profit on fills.
Requiring a quote one tick above the high for execution reduced recent net
further to $19,600.68 at 0.1R and $20,021.78 at 1R. Under that assumption
both variants also trailed the controls in 2016–19.

## Moving the stop when the TP is placed

The original stop stays active until TP submission. At that quote, move the
stop to the fill plus 0, 1 or 3 ticks. A marketable TP fills first. Otherwise,
if the quote is already at or below the new stop, exit at the available price.
For subsequent quotes the replay assumes execution at the stop level.
One MNQ tick is $0.50 in the model. After $1.02 in fees, exact stop fills
return −$1.02 at entry, −$0.52 at +1 tick and +$0.48 at +3 ticks.
Two ticks would still leave a $0.02 loss.

| Threshold | Stop after confirmation | 2016–19 net | 2020–Dec 4, 2026 net | Recent max equity DD | Recent net / DD |
|---|---|---:|---:|---:|---:|
| 0.1R | Close immediately | −$1,890.94 | $27,049.52 | $3,635.50 | 7.44 |
| 0.1R | Entry | −$1,242.46 | $30,933.18 | $3,805.16 | 8.13 |
| 0.1R | Entry + 1 tick | −$1,177.30 | $30,643.52 | $3,782.66 | 8.10 |
| 0.1R | Entry + 3 ticks | −$1,222.20 | $30,400.64 | $3,737.66 | 8.13 |
| 1R | Close immediately | $4,601.66 | $30,003.72 | $7,562.52 | 3.97 |
| 1R | Entry | $5,487.60 | $24,100.62 | $10,579.12 | 2.28 |
| 1R | Entry + 1 tick | $5,287.28 | $24,314.02 | $10,560.62 | 2.30 |
| 1R | Entry + 3 ticks | $5,366.58 | $24,367.94 | $10,482.62 | 2.32 |

At 0.1R, the +1 tick stop added $7,822.32 over leaving the original stop
in place since 2020. On shared entries, it avoided 1,075 original stop losses
(+$70,974.50), gave up 1,561 eventual TP fills (−$65,891.00) and improved
104 session exits (+$617.50). Changes to which entries traded added $2,121.32.
Compared with the close exit, it earned $3,594 more, including $2,544.82
in 2025 alone, and increased maximum equity drawdown by $147.16.

Requiring one tick through the TP reduced recent 0.1R net to $27,365.62
at +1 and $27,191.24 at +3. Net/DD fell to 6.72 and 6.75. Over 2016–Dec 4,
2026, both stricter runs trailed the close exit ($24,470.00 and $24,468.52
versus $25,158.58). As a separate cost check, subtracting $0.50 for each
resting breakeven stop fill after activation on those stricter paths reduced
recent net to $25,846.12 and $25,619.24. This charges only the added stop
orders and leaves all other executions unchanged.

## Verification and reproduction

Run [the Python study](../../../python/analyze_rtl_close_high_tp.py) with the
December 5 minute cache, small-target ledgers and December 13 tester exports.
It compares both controls to the saved replay trades and checks 22,671
0.1R trades against MT5. The 10,764 recent 1R trades also matched the saved
December 12 MT5 deal export on entry and exit minute, prices and gross profit
in a separate check. The new exits are Python simulations. The minute path
models quote order and cannot establish actual queue fills.

The study checks the first qualifying close, high and subsequent quote path
for each TP. [Order tests](../../../python/test_rtl_close_high_tp.py) cover
gaps, competing fills, stop offsets, session cutoffs and both thresholds.
The 18 ledgers, `summary.csv`, `attribution.csv` (versus close) and
`stop_changes.csv` (versus original stop) are in `Reports/rtl_close_high_tp/`.
