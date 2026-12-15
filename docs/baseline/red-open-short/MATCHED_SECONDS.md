# Replaying the excluded one-minute shorts on MNQ seconds

16 December 2026 · [Original ambiguity test](MT5.md) · [Matching code](../../../python/red_open_match_seconds.py)

For the fixed 10-point rule, **242 trades were profitable under every modeled ordering, 589 were losses and 13 depended on the order of prints inside a second**. All 844 original excluded trades triggered somewhere in the same half hour. The profit count is 242–255 (28.7%–30.2%) after $1.02 fees per MNQ round trip.

## Which trades were matched?

Use the MNQ one-second bars covering 24 December 2025 through 23 March 2026 UTC. Aggregate them to minutes and match the original excluded entries back to the same instrument, M30 start and rule. Recompute the first qualifying cross and running stop on seconds. The minute's modeled entry time can change. The 844 are actual simulated entries from the original minute replay, excluding 233 additional ambiguous candidates that did not trigger under that replay.

The longer 2020–26 study had 13,206 excluded NQ trades. Only 822 of their candle timestamps overlap the eligible MNQ seconds, and NQ and MNQ can have different opens, highs and crossings. Those trades cannot be directly resolved from this file.

## Results

| Minimum | M1 trades excluded | Execution resolved on seconds | Wins among those | Losses among those | Additional certain losses | Win/loss uncertain |
|---|---:|---:|---:|---:|---:|---:|
| 10 points | 844 | 787 | 242 | 545 | 44 | 13 |
| 30% of previous 20 M30 ranges | 327 | 309 | 109 | 200 | 14 | 4 |
| 30% with a 5-point floor | 327 | 309 | 109 | 200 | 14 | 4 |

For the 787 fixed-rule trades with resolved execution the net was +$3,264.76. The 242 winners averaged +$89.67 and 545 losses averaged −$33.83. The original minute model credited these same 787 with 253 winners. Twelve of them became losses on seconds and one losing trade became a win.

For all 844 the original minute model credited 270 winners and +$2,663.62. The default second replay estimated 255 winners and +$2,171.12. Forcing each second high first gave 246 winners and +$1,650.62. Low first gave 254 winners and +$2,130.62. Allowing a second visit to the high after the low gave 242 winners and +$1,422.62. The dollar totals are scenarios. The precise net depends on the unresolved stops and fills.

## How a loss may be certain even when its size is unknown

A second that reaches the required rise and crosses the trigger can also visit the high again after entry. A winning short must survive that second and all later highs. Its largest possible surviving stop is the running high through its entry second. If even that stop is hit later, or if the exit cannot cover fees, the trade loses under that entry. When the low could have preceded the first qualifying rise and the close is still above the trigger, also test the possibility of deferring entry. Stop and entry orders use level fills inside a second and worse opening prices on gaps. No target is used.

The source is one-second OHLCV, so exact tick order and bid/ask fills remain unknown. All 4,683,542 parsed source rows and fields matched the compressed file before contract selection. No synthetic MT5 tick export was used.

Run `venv\Scripts\python.exe python\red_open_match_seconds.py` after the original audit. The ledger in `Reports/red_open_short_20261215/range20/path_audit/points_10/matched/` records the default prices and net, the stricter execution ambiguity flag and the win/loss classification. The 23 red-open tests passed.
