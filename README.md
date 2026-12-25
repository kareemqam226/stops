# stops

Two numbers decide a trade before the entry does: the distance the stop needs
so it is not sitting inside the noise, and the distance the risk unit can pay
for. This computes both on the same bars and shows where they disagree.

Volatility sets the first: a stop at one 5-minute ATR, or 1.5, or 2. Sizing sets
the second: at 250 dollars of risk, commission 1.25 per side and one tick of
slippage each way, how many contracts the stop distance leaves room for.

## Run

```bash
python3 fetch_bars.py "NQ=F" 60d data/nq_5m.csv
python3 fetch_bars.py "MGC=F" 60d data/mgc_5m.csv
python3 test_stops.py       # 10 tests
python3 measure_stops.py    # prints the tables, writes results.json
```

## Results

50 sessions of 5-minute bars per instrument, ATR taken over the last 14 bars of
each session, median across sessions.

NQ, 5-minute ATR median 43.12 points (p10 27.21, p90 83.27):

| stop | points | ticks | risk per contract | contracts at 250 |
|---|---|---|---|---|
| 1x ATR | 43.12 | 172 | 874.82 | 0 |
| 1.5x ATR | 64.67 | 258 | 1,305.98 | 0 |
| 2x ATR | 86.23 | 344 | 1,737.14 | 0 |
| 3x ATR | 129.35 | 517 | 2,599.46 | 0 |

MNQ, same stop distances:

| stop | risk per contract | contracts at 250 |
|---|---|---|
| 1x ATR | 89.73 | 2 |
| 1.5x ATR | 132.85 | 1 |
| 2x ATR | 175.96 | 1 |
| 3x ATR | 262.20 | 0 |

Gold, 5-minute ATR median 3.5 points (p10 2.55, p90 6.68):

| stop | points | ticks | GC risk | GC contracts | MGC risk | MGC contracts |
|---|---|---|---|---|---|---|
| 1x ATR | 3.5 | 34 | 372.50 | 0 | 39.50 | 6 |
| 1.5x ATR | 5.25 | 52 | 547.50 | 0 | 57.00 | 4 |
| 2x ATR | 7.0 | 69 | 722.50 | 0 | 74.50 | 3 |
| 3x ATR | 10.5 | 104 | 1,072.49 | 0 | 109.50 | 2 |

## What it says

- A stop at one 5-minute ATR on NQ costs 874.82 dollars per contract. At 250
  dollars of risk the answer is zero contracts, and it stays zero at every
  multiple. The stop distance is not the problem; the contract is.
- The same stop on MNQ costs 89.73 and allows 2 contracts at 1x ATR, 1 at 1.5x
  and 2x, and 0 at 3x. That is the whole argument for the micro in one column.
- Gold repeats it more sharply: one ATR is 372.50 on GC (zero contracts) and
  39.50 on MGC (six).
- The spread between p10 and p90 ATR is roughly 3x on both instruments, so a
  fixed stop in points is either too tight on a fast day or too wide on a slow
  one. Sizing off volatility rather than a fixed number of points is what keeps
  the risk unit honest.

## Caveats

- One instrument pair, 60 days, one volatility measure (5-minute ATR over 14
  bars). A different window changes the numbers, not the ordering.
- Commission and slippage are stated assumptions, not a broker quote.
- ATR says how far price travels, not where the stop belongs. Structure still
  decides placement; this only answers whether the risk unit can pay for it.
- Yahoo's delayed 5-minute bars, front-month continuous contracts, so rolls are
  inside the series.
