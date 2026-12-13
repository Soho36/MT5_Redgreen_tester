"""Two independent one-MNQ strategies on the small-target replay's shared quote path.

Run from the project root after compare_small_targets.py. Fees and the one-tick
round-trip stress are charged per side in cents. Orders and fills stay fixed.

Besides the three pairs, the script prints two contracts of one strategy, the
recent period with and without 2026, each year from flat, the fee per unit of
risk by year and the early period with the fee scaled to the 2026 index level.
If the local December 13 native outputs exist, it also checks the EA's Journal
summaries and MT5's own report figures against the replay.
"""
import re

import numpy as np
import pandas as pd

import compare_small_targets as study
import rtl_weekly_engine as engine
from analyze_rtl_gg_continuation import quote_indices, replay_quotes
from analyze_rtl_split_exit import load_control
from project_paths import PROJECT_ROOT

FEE = 51  # cents per contract per side
HALF_TICK = round(study.TICK * study.POINT * 100 / 2)
EARLY, RTL, GG = "RTL 0.1R", "RTL 1R", "GG 1R"
PAIRS = ((RTL, GG), (EARLY, GG), (EARLY, RTL))
END = study.PERIODS[study.MAIN[-1]][1]
SPLITS = (("2020-2025", "2020-01-01", "2026-01-01"), ("2026 through Dec 4", "2026-01-01", END))
# Gross single-contract equity drawdowns in the MT5 reports through Dec 4, 2026.
NATIVE_DD = {EARLY: 3195.50, RTL: 6898.50, GG: 6092.00}
# Journal lines and saved reports of the RTL_GG_Independent runs (docs/baseline/rtl-gg-continuation/MT5.md).
NATIVE = PROJECT_ROOT / "Reports/rtl_gg_independent_20261213"
SUMMARY = re.compile(r"(\d{4})\.\d\d\.\d\d 23:59:59\s+RTL (\d+) closed, gross (-?[\d.]+) \| GG (\d+) closed, "
                     r"gross (-?[\d.]+)[^\n]*\n[^\n]*At ([\d.]+) per side \| estimated net (-?[\d.]+) \| "
                     r"max equity DD ([\d.]+)")


def portfolio(first, second, ticks, fee=FEE):
    """Combine the two legs at each quote before measuring the decline."""
    gross_a, paid_a = first
    gross_b, paid_b = second
    cost = fee + ticks * HALF_TICK
    equity = gross_a + gross_b - cost * (paid_a + paid_b)
    return int(equity[-1]), *drawdown(equity)


def mark_leg(trades, minutes, prices):
    """Gross equity in cents and sides paid through each quote, with initial zero."""
    entries = quote_indices(minutes, trades.entry_time)
    exits = quote_indices(minutes, trades.exit_time)
    if (entries > exits).any() or (entries[1:] <= exits[:-1]).any():
        raise ValueError("Expected chronological, non-overlapping trades within each leg")
    np.testing.assert_array_equal(study.POINT * (trades.exit_price - trades.fill), trades.gross)
    assert (prices[entries] >= trades.fill.to_numpy()).all()

    gross = np.zeros(len(prices) + 1, dtype=np.int64)
    sides = np.zeros(len(prices) + 1, dtype=np.int32)
    last = balance = 0
    for i, (start, end, fill, pnl) in enumerate(zip(entries, exits, trades.fill, trades.gross)):
        # Entry is marked immediately. At the exit quote the recorded execution
        # price applies, even when the quote has passed the protective stop.
        gross[last + 1:start + 1] = balance
        sides[last + 1:start + 1] = 2 * i
        gross[start + 1:end + 1] = balance + np.rint(100 * study.POINT * (prices[start:end] - fill))
        sides[start + 1:end + 1] = 2 * i + 1
        balance += round(100 * pnl)
        last = end
    gross[last + 1:] = balance
    sides[last + 1:] = 2 * len(trades)
    assert balance == round(100 * trades.gross.sum())
    return gross, sides


def drawdown(equity):
    """Maximum drawdown and indices of its peak and trough, earliest ties first."""
    loss = np.maximum.accumulate(equity) - equity
    trough = int(loss.argmax())
    peak = int(equity[:trough + 1].argmax())
    return int(loss[trough]), peak, trough


def timestamp(minutes, index):
    if index == 0:
        return "start"
    minute, tick = divmod(index - 1, len(engine.TICK_SECONDS))
    return str(engine.stamp(*divmod(minutes[minute], 1440), tick))


def between(ledgers, start, stop):
    return {name: t.loc[t.session.ge(start) & t.session.lt(stop)] for name, t in ledgers.items()}


def mark_all(trades, minutes, prices):
    """Mark every leg on one quote path cropped to these trades."""
    # Crop only the quote path. A trade submitted before midnight can close the next day.
    start = minutes.searchsorted(min(study.minutes(t.entry_time).min() for t in trades.values()))
    stop = minutes.searchsorted(max(study.minutes(t.exit_time).max() for t in trades.values()), side="right")
    minutes, prices = minutes[start:stop], prices[4 * start:4 * stop]
    return minutes, {name: mark_leg(t, minutes, prices) for name, t in trades.items()}


def alone(leg):
    """A pair whose second leg never trades."""
    return leg, (np.zeros_like(leg[0]), np.zeros_like(leg[1]))


def compare(period, ledgers, minutes, prices):
    trades = {name: study.period(t, period) for name, t in ledgers.items()}
    minutes, legs = mark_all(trades, minutes, prices)
    daily = pd.DataFrame({name: (t.gross - 2 * FEE / 100).groupby(t.session).sum()
                          for name, t in trades.items()}).fillna(0)
    shared = trades[RTL].merge(trades[EARLY], on=["entry_time", "fill", "sl"], validate="1:1")
    print(f"\n{period}  Same RTL entry time, price and stop: {len(shared)} of {len(trades[RTL])}")
    print("Daily net correlation by submission session\n", daily.corr().round(4).to_string())
    for name, (gross, sides) in legs.items():
        dd = drawdown(gross)[0] / 100
        if period == study.MAIN[-1]:
            assert dd == NATIVE_DD[name], (name, dd)
        print(f"{name}: {len(trades[name])} trades, gross {gross[-1]/100:.2f}, "
              f"net {(gross[-1] - FEE * sides[-1])/100:.2f}, gross equity DD {dd:.2f}, "
              f"fees {FEE * sides[-1] / gross[-1]:.0%} of gross")

    # Two extra ticks per round trip is one full tick on each side.
    for a, b in PAIRS:
        gross, gross_dd, _, _ = portfolio(legs[a], legs[b], 0, fee=0)
        print(f"{a} + {b}, before any fee: gross {gross/100:.2f}, equity DD {gross_dd/100:.2f}")
        for ticks in (0, 1, 2):
            cost = FEE + ticks * HALF_TICK
            net, dd, peak, trough = portfolio(legs[a], legs[b], ticks)
            assert net == round(100 * (trades[a].gross.sum() + trades[b].gross.sum())) - (
                2 * cost * (len(trades[a]) + len(trades[b])))
            changes = {name: int(g[trough] - g[peak]) - cost * int(n[trough] - n[peak])
                       for name, (g, n) in legs.items()}
            assert changes[a] + changes[b] == -dd
            print(f"{a} + {b}, {ticks} extra tick{'s' * (ticks > 1)}: net {net/100:.2f}, equity DD {dd/100:.2f}, "
                  f"net/DD {net/dd:.4f}, {timestamp(minutes, peak)} to {timestamp(minutes, trough)}")
            print("  Each leg over this window: " + ", ".join(f"{k} {v/100:+.2f}" for k, v in changes.items()))

    # Two contracts of one strategy double its profit and drawdown, so they keep its ratio.
    for name, leg in legs.items():
        for ticks in (0, 1, 2):
            net, dd, _, _ = portfolio(leg, leg, ticks)
            single, single_dd, _, _ = portfolio(*alone(leg), ticks)
            assert (net, dd) == (2 * single, 2 * single_dd)
            print(f"Two {name}, {ticks} extra tick{'s' * (ticks > 1)}: net {net/100:.2f}, "
                  f"equity DD {dd/100:.2f}, net/DD {net/dd:.4f}")
    return trades, legs


def splits(ledgers, minutes, prices):
    """The recent comparison with and without 2026, each part starting flat."""
    for label, start, stop in SPLITS:
        _, legs = mark_all(between(ledgers, start, stop), minutes, prices)
        print(f"\n{label}")
        for a, b in (*PAIRS, *((name, name) for name in legs)):
            for ticks in (0, 2):
                net, dd, _, _ = portfolio(legs[a], legs[b], ticks)
                print(f"  {a} + {b}, {ticks} extra ticks: net {net/100:.2f}, equity DD {dd/100:.2f}, "
                      f"net/DD {net/dd:.4f}")


def by_year(ledgers, minutes, prices):
    """Each calendar year from flat, at $0.51 per side and with a full tick more on each side."""
    rows = {}
    for year in range(int(study.PERIODS[study.MAIN[0]][0][:4]), int(END[:4]) + 1):
        _, legs = mark_all(between(ledgers, f"{year}-01-01", min(f"{year + 1}-01-01", END)), minutes, prices)
        for ticks in (0, 2):
            for a, b in PAIRS:
                net, dd, _, _ = portfolio(legs[a], legs[b], ticks)
                rows.setdefault(ticks, {}).setdefault(year, {}).update(
                    {f"{a} + {b} net": net / 100, f"{a} + {b} DD": dd / 100})
    base, early, third = (f"{a} + {b}" for a, b in PAIRS)
    for ticks, data in rows.items():
        table = pd.DataFrame(data).T
        table["DD change %"] = 100 * (table[f"{early} DD"] / table[f"{base} DD"] - 1)
        print(f"\nEach year from flat with {ticks} extra ticks, net and maximum equity drawdown\n"
              + table.round(2).to_string())
        ratio = {name: table[f"{name} net"] / table[f"{name} DD"] for name in (early, third)}
        for label, years in (("2016-19", table.index < 2020), ("2020 on", table.index >= 2020)):
            part = table.loc[years]
            print(f"{label}: {early} had a smaller DD than {base} in "
                  f"{(part[f'{early} DD'] < part[f'{base} DD']).sum()} of {len(part)} years and more net in "
                  f"{(part[f'{early} net'] > part[f'{base} net']).sum()}. "
                  f"Its net/DD beat {third} in {(ratio[early][years] > ratio[third][years]).sum()}.")


def costs_in_r(ledgers):
    """The fee is fixed in dollars, while signal candles grow with the index level."""
    for name, t in between(ledgers, study.PERIODS[study.MAIN[0]][0], END).items():
        points = t.fill - t.sl
        frame = pd.DataFrame({"gross R": t.gross / (study.POINT * points),
                              "fee R": 2 * FEE / 100 / (study.POINT * points),
                              "points": points, "% of price": 100 * points / t.fill, "price": t.fill})
        table = frame.groupby(t.session.dt.year).mean()
        table.insert(0, "trades", t.groupby(t.session.dt.year).size())
        print(f"\n{name} by year: mean gross R, mean round-trip fee in R and signal size\n"
              + table.round({"gross R": 4, "fee R": 4, "points": 1, "% of price": 3, "price": 0}).to_string())


def scaled_fee(ledgers, minutes, prices):
    """A rough what-if: the early trades with the fee scaled to the 2026 index level."""
    early = between(ledgers, *study.PERIODS[study.MAIN[0]])
    late = between(ledgers, "2026-01-01", END)
    scale = pd.concat([t.fill for t in early.values()]).mean() / pd.concat([t.fill for t in late.values()]).mean()
    fee = round(FEE * scale)
    _, legs = mark_all(early, minutes, prices)
    print(f"\n2016-19 mean fill is {scale:.4f} of the 2026 mean. Scaled fee {fee} cents per side.")
    for cents in (FEE, fee, 0):
        for a, b in (*PAIRS, *((name, name) for name in legs)):
            net, dd, _, _ = portfolio(legs[a], legs[b], 0, fee=cents)
            print(f"  {cents:>2} cents, {a} + {b}: net {net/100:.2f}, equity DD {dd/100:.2f}, net/DD {net/dd:.4f}")


def parse_summaries(text):
    """(year, RTL trades, RTL gross, GG trades, GG gross, fee per side, net, DD) per completed EA run."""
    return [(int(year), int(rtl_n), float(rtl), int(gg_n), float(gg), float(fee), float(net), float(dd))
            for year, rtl_n, rtl, gg_n, gg, fee, net, dd in SUMMARY.findall(text)]


def leg_names(trades, rtl_n, gg_n):
    """Name the enabled legs by their trade counts."""
    rtl = {len(trades[EARLY]): EARLY, len(trades[RTL]): RTL, 0: None}[rtl_n]
    gg = {len(trades[GG]): GG, 0: None}[gg_n]
    return [name for name in (rtl, gg) if name]


def native_journal(results):
    """The EA's own fee-adjusted summaries from every completed December 13 run."""
    path = NATIVE / "tester_log_summary.txt"
    if not path.exists():
        print(f"\nNative Journal check skipped: {path} is missing")
        return
    runs = {}
    for year, rtl_n, rtl, gg_n, gg, fee, net, dd in parse_summaries(path.read_text(encoding="utf-8")):
        period = study.MAIN[0] if year < 2020 else study.MAIN[-1]
        trades, legs = results[period]
        names = leg_names(trades, rtl_n, gg_n)
        assert fee * 100 == FEE
        for name, gross in zip(names, [g for n, g in ((rtl_n, rtl), (gg_n, gg)) if n]):
            assert round(100 * gross) == round(100 * trades[name].gross.sum()), (name, gross)
        pair = (legs[names[0]], legs[names[1]]) if len(names) == 2 else alone(legs[names[0]])
        replay_net, replay_dd, _, _ = portfolio(*pair, 0)
        assert (round(100 * net), round(100 * dd)) == (replay_net, replay_dd), (names, net, dd)
        runs[(period, " + ".join(names))] = runs.get((period, " + ".join(names)), 0) + 1
    print(f"\nEA Journal summaries in {path.name} all match the replay to the cent:")
    for (period, label), count in runs.items():
        print(f"  {period} {label}: {count} run{'s' * (count > 1)}")


def report_values(path):
    """Labelled summary values and the input list from an MT5 report saved as xlsx."""
    sheet = pd.read_excel(path, header=None, nrows=60)
    values, inputs = {}, {}
    for r in range(len(sheet)):
        row = [v for v in sheet.iloc[r] if pd.notna(v)]
        for i, cell in enumerate(row):
            text = str(cell)
            if text.endswith(":") and i + 1 < len(row):
                values[text[:-1]] = str(row[i + 1])
            elif "=" in text and not text.endswith("="):
                key, _, value = text.partition("=")
                inputs[key] = value
    return values, inputs


def native_reports(results, ledgers):
    """MT5's own figures for the saved reports: gross of fees, marked on the netted position."""
    trades, legs = results[study.MAIN[-1]]
    for path in sorted(NATIVE.glob("RTL_GG_ind_*.xlsx")):
        values, inputs = report_values(path)
        assert values["Period"].endswith("(2020.01.01 - 2026.12.05)"), values["Period"]
        names = [{0.1: EARLY, 1.0: RTL}[float(inputs["RTLExitR"])]] if inputs["EnableRTL"] == "true" else []
        names += [GG] if inputs["EnableGG"] == "true" and float(inputs["GGExitR"]) == 1.0 else []
        pair = (legs[names[0]], legs[names[1]]) if len(names) == 2 else alone(legs[names[0]])
        gross, gross_dd, _, _ = portfolio(*pair, 0, fee=0)
        net, dd, _, _ = portfolio(*pair, 0)
        closed = pd.concat([trades[n][["exit_time", "gross"]] for n in names]).sort_values("exit_time", kind="stable")
        balance = np.r_[0, np.rint(100 * closed.gross).astype(np.int64).cumsum()]
        balance_dd = drawdown(balance)[0]

        def amount(label):
            return round(100 * float(values[label].split("(")[0].replace(" ", "")))

        assert int(values["Total Trades"]) == sum(len(trades[n]) for n in names)
        assert np.isclose(float(values["OnTester result"]), net / dd, rtol=0, atol=1e-9)
        drift = {label: amount(label) - mine for label, mine in (
            ("Total Net Profit", gross), ("Equity Drawdown Maximal", gross_dd),
            ("Balance Drawdown Maximal", balance_dd))}
        assert all(abs(cents) <= 500 for cents in drift.values()), drift
        print(f"{path.name}, {' + '.join(names)}: MT5 gross {amount('Total Net Profit')/100:.2f}, equity DD "
              f"{amount('Equity Drawdown Maximal')/100:.2f}, balance DD {amount('Balance Drawdown Maximal')/100:.2f}; "
              f"replay {gross/100:.2f}, {gross_dd/100:.2f}, {balance_dd/100:.2f}; OnTester = replay net/DD "
              f"{net/dd:.4f}; netting differences in cents {drift}")


def main():
    gg = pd.read_csv(study.RUN / "trades_gg_1.0.csv", parse_dates=["session", "entry_time", "exit_time"])
    ledgers = {RTL: load_control(1.0), GG: gg, EARLY: load_control(0.1)}
    study.check_report(gg, ("GG", 1.0))
    study.check_report(ledgers[EARLY], ("RTL", 0.1))
    recent = study.period(ledgers[RTL], study.MAIN[-1])
    assert (len(recent), recent.gross.sum()) == (10_764, 40_983)
    bars = engine.load_minutes(cache=study.CACHE, source=study.SOURCE)
    minutes = bars["day"] * 1440 + bars["minute"]
    prices = replay_quotes(bars)
    results = {period: compare(period, ledgers, minutes, prices) for period in study.MAIN}
    splits(ledgers, minutes, prices)
    by_year(ledgers, minutes, prices)
    costs_in_r(ledgers)
    scaled_fee(ledgers, minutes, prices)
    native_journal(results)
    if any(NATIVE.glob("RTL_GG_ind_*.xlsx")):
        print("\nMT5 reports saved from the manual runs")
        native_reports(results, ledgers)


if __name__ == "__main__":
    main()
