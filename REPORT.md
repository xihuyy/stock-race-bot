# stock-race-bot — dev report

Competition: **Race a tokenized stock trading bot live for 24 hours**
(`stocks-race-24h-20261202-0400`). Bot: `main.py` (Python 3.13, stdlib only).

## Strategy

Dip-buy, one symbol at a time, long only, on the four xStocks
(NVDAX, QQQX, SPYX, TSLAX):

- Per symbol, track the highest high of the last 15 one-minute bars.
- Buy a quarter of equity when the close has pulled back **0.4% or more**
  below that high **and** the close is above the previous close (uptick
  confirmation: the dip is turning, not still falling).
- Exit at **+1.0% above the entry** (take the bounce) or **−1.5% below it**
  (the dip was a falling knife). The stop is deliberately wider than the
  take: a dip that keeps falling usually recovers part of the way, and the
  wider stop keeps the bot from being shaken out of bounces that dip a
  little further first.
- No new entries in the final 90 minutes of the window (computed from the
  bar time in each batch; the window is 1,440 one-minute bars): an entry
  that late usually ends in the forced flatten, paying the ~42 bps round
  trip for nothing.

## Dev result (frozen 24h window, 1,440 bars, 2026-12-01 04:00 → 2026-12-02 04:00 UTC)

| metric | value |
|---|---|
| Net PnL | **+$2.93** on $1,000 paper money |
| Trades | **23** (12 buys, 11 sells; +1 end flatten) |
| Round trips | 12 — 9 winners, 3 losers |
| Max drawdown | **0.78%** |
| Dev gate (PnL > $0) | **PASS** |
| Race guardrail (≥ 20 trades, DD ≤ 25%) | **PASS on dev (23 trades, 0.78% DD)** |

Verified by exact protocol replay of the real `main.py` (two runs,
identical order logs — deterministic; exit 0, no stderr). This VM has no
Python 3.13 and no Docker, so the kit's `grade-local --driver process`
could not run; the replay speaks agent-fun/bars-replay/v1 to the bot and
applies the kit harness's fill math (10 bps fee, 5 bps slippage,
constant-product impact, fills at the next bar's open).

### Round trips

| symbol | buy bar | buy $ | exit bar | exit $ | PnL $ |
|---|---|---|---|---|---|
| NVDAX | 162 | 152.01 | 328 | 153.30 | +1.62 |
| NVDAX | 361 | 155.17 | 364 | 156.53 | +1.69 |
| NVDAX | 373 | 157.09 | 430 | 158.76 | +2.16 |
| NVDAX | 436 | 158.56 | 456 | 159.99 | +1.75 |
| NVDAX | 469 | 160.11 | 564 | 157.44 | −4.68 |
| NVDAX | 565 | 157.88 | 658 | 159.21 | +1.60 |
| TSLAX | 643 | 416.69 | 681 | 420.65 | +1.87 |
| TSLAX | 696 | 419.33 | 748 | 423.13 | +1.77 |
| QQQX | 666 | 666.12 | 997 | 671.86 | +1.66 |
| NVDAX | 666 | 157.99 | 1118 | 155.31 | −4.75 |
| NVDAX | 1120 | 155.60 | 1263 | 156.93 | +1.64 |
| TSLAX | 759 | 422.92 | 1439 (flatten) | 418.05 | −3.40 |

NVDA did most of the work (16 of 23 trades); QQQX and SPYX barely move
(whole-day ranges 1.84% and 0.87%), so they contribute almost nothing.

## Why this shape (what was tested)

About 500 strategy variants were backtested on the dev window with a
faithful local replay of the fill model:

- **Slow Donchian breakout** (the BTC race winner's shape, 60–120 bar
  channel, 1% trail): passes the dev gate (+$21.46) but only **6 trades**
  — far below the race window's 20-trade guardrail, so it would rank
  below every entry that meets the bar and take no reward.
- **Momentum rotation** (house bot and variants): all lose (−$9 to −$26);
  the house momentum bot itself loses $25.19 on 75 trades.
- **EMA cross** (house bot): −$65.59 on 177 trades.
- **Fast Donchian / tight trails** (0.5–0.7% trail, 15–30 bar channel):
  reach 20–24 trades but lose $17–$28 — the ~42 bps round-trip cost
  eats every whipsaw.
- **Dip-buy**: the only family that clears both bars. The uptick
  confirmation is essential — without it the same parameters lose money,
  because the fill lands at the next bar's open and a dip that is still
  falling gaps further down. The winning neighbourhood (L 15–45,
  dip 0.4–0.5%, take +1.0%, stop −1.5%, 25% allocation) is positive at
  several nearby parameter sets (+$0.38 to +$1.41), not a single lucky
  point. A 4-hour time-stop was tested and rejected: its effect flips
  sign with the parameter (one-trade noise), so it would be overfitting.
- **Final-90-minute entry cutoff** (revision 2): the only entry in the
  last 90 minutes of the dev window (NVDA buy, bar 1374) lost $1.52 to
  the flatten; blocking it lifts the result from +$1.41 (24 trades) to
  **+$2.93 (23 trades)**.

Honest caveat: the edge is thin (+$2.93 on a $1,000 bankroll, one dev
day). The dev window was a mild up day for all four symbols, and the
race window is a different day — this entry is a lottery ticket, not a
proven edge. What it does guarantee is a valid, guardrail-meeting entry:
dev-profitable, 23 trades, 0.78% max drawdown, deterministic.

## Files

- `main.py` — the bot (stdlib only; `vendor/makefun_bars.py` is the
  kit's SDK shim, byte-identical).
- `REPORT.md` — this file.
- `README.md` — repo readme with the make.fun badges.
- `LICENSE` — MIT.
