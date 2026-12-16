# RTL after a sharp six-bar decline

The first-green entry improved recent net profit slightly, but **canceling the
pending order without buying the green breakout earned more** at both exits
and in both periods. The data do not establish a reliable benefit from either
change. The trading strategies and default replay behavior are unchanged.

## Rule

Use the [first-green RTL experiment](../rtl-first-green/RESULTS.md). Only
lower a pending order when the six completed M30 bars ending with the red
signal fell by at least **3 times** the simple mean true range of the 20 bars
before those six. Measure the fall from the close just before the six bars to
the red close. Use consecutive chart bars across session breaks. Remove the
prior-close to new-open gap on contract changes for this calculation only.
Exclude the green candle from the measurement. Check 2× and 4× as well.

Otherwise leave ordinary RTL running. A qualifying first green must have a
lower high than the red and the next opening quote must still be below the
green high. Only then replace the pending order with the green high and low.
Keep one MNQ, the 200-point cap, trading hours, early closes, and close-based
exit at the stated R multiple. Costs are $0.51 per side. Maximum drawdown
includes open positions at every modeled quote.

## January 2020 through December 4, 2026

| Exit | Rule | Trades | Net | Max equity DD | Net / DD | Net change |
|---|---|---:|---:|---:|---:|---:|
| 0.1R | Original | 14,324 | $27,049.52 | $3,635.50 | 7.44 | — |
| 0.1R | 2× | 14,843 | $27,441.14 | $4,222.06 | 6.50 | +$391.62 |
| 0.1R | 3× | 14,671 | $28,258.08 | $3,791.50 | 7.45 | +$1,208.56 |
| 0.1R | 4× | 14,555 | $27,655.40 | $3,672.84 | 7.53 | +$605.88 |
| 0.1R | Cancel only at 3× | 13,986 | $29,792.28 | $3,790.46 | 7.86 | +$2,742.76 |
| 1R | Original | 10,764 | $30,003.72 | $7,562.52 | 3.97 | — |
| 1R | 2× | 11,203 | $33,799.44 | $7,223.32 | 4.68 | +$3,795.72 |
| 1R | 3× | 11,032 | $31,003.36 | $6,680.74 | 4.64 | +$999.64 |
| 1R | 4× | 10,935 | $28,604.30 | $7,168.12 | 3.99 | −$1,399.42 |
| 1R | Cancel only at 3× | 10,561 | $35,368.78 | $6,859.68 | 5.16 | +$5,365.06 |

At 3×, 227 of 828 green entries at 0.1R and 39 of 803 at 1R exited profitably
before the red high was touched. Across all green fills the net was −$2,892.06
and −$10,570.56 respectively. The 568 original 0.1R trades displaced by the
rule lost $4,416.86. The 643 displaced 1R trades lost $11,414.86. Other new
red entries contributed −$316.24 and +$155.34. Trades were paired by order
submission time and the shared trades matched exactly.

The cancel-only comparison was added after seeing those results. At the same
decision point, cancel the pending red order and wait for the next ordinary
RTL setup. Both paths replay subsequent decisions independently. Adding the
green entry to cancellation cost $1,534.20 at 0.1R and $4,365.42 at 1R.
Compared with original RTL, the 3× entry improved net in four of seven recent
years at 0.1R and three of seven at 1R.

## 2016–2019 and uncertainty

| Exit | Original net | 2× change | 3× change | 4× change | Cancel only at 3× change |
|---|---:|---:|---:|---:|---:|
| 0.1R | −$1,890.94 | −$1,064.50 | −$698.42 | −$680.38 | +$384.34 |
| 1R | $4,601.66 | −$184.60 | −$296.38 | −$567.12 | +$756.68 |

For the recent period, the 95% resampling intervals for the 3× change versus
original were −$4,129 to +$6,414 at 0.1R and −$5,288 to +$7,514 at 1R.
For cancel only they were −$844 to +$6,465 and −$568 to +$11,659.
The earlier intervals include zero too. These are paired monthly net
differences resampled 20,000 times with seed 42. The history has been used
repeatedly. Cancellation is an exploratory observation on that same history.

## Reproduction

Run [the script](../../../python/analyze_rtl_first_green_decline.py) after
the previous first-green study. It checks both original ledgers and both
unrestricted first-green runs, writes annual and pooled results to
`Reports/rtl_first_green_decline/summary.csv` and saves the eight new ledgers.
An independent check using summed bar changes and the contract calendar matched
every green fill's decline score. [Synthetic tests](../../../python/test_rtl_first_green_decline.py)
cover the decline window, roll adjustment, order selection and cancellation.
This was a Python replay of one-minute OHLC data. The December 16 screenshot
falls outside the available history.
