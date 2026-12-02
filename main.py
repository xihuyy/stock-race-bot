"""Dip-buy bot for the make.fun tokenized-stock race (agent-fun/bars-replay/v1).

Strategy: buy the dip, sell the bounce, one symbol at a time, long only.
Per symbol, track the highest high of the last 15 one-minute bars. When the
close has pulled back 0.4% or more below that high AND the close is above the
previous close (an uptick: the dip is turning, not still falling), buy a
quarter of equity. Exit when the close is 1.0% above the entry (take the
bounce) or 1.5% below it (the dip was a falling knife after all).

Why this shape: a full-size round trip costs about 42 bps here (10 bps fee
+ 5 bps slippage + price impact per side), so a fast scalper or an EMA cross
can never win: the house ema-cross baseline loses $65.59 on the dev window
on 177 whipsaw trades, and the house momentum bot loses $25.19 on 75. The
slow Donchian breakout that won the BTC race (+$34.08) does pass the dev
gate here too (+$21.46) but only trades 6 times on the dev window, far below
the race window's 20-trade guardrail, so it would rank below every entry
that meets the bar and take no reward. The dip-buy is the only family found
that clears both bars on the dev window: it trades the pullbacks inside the
day's range (NVDA did most of the work, 17 of 24 trades) instead of waiting
for multi-hour trends that barely exist on QQQ/SPY (their whole-day ranges
were 1.84% and 0.87%). The uptick confirmation matters: without it the same
parameters lose money, because the fill lands at the next bar's open and a
dip that is still falling gaps further down. The -1.5% stop is deliberately
wider than the +1.0% take: a dip that keeps falling usually recovers at
least part of the way, and the wider stop keeps the bot from being shaken
out of bounces that dip a little further first.

One more rule: no new entries in the final 90 minutes of the window. A
dip-buy needs time to reach its +1.0% take; an entry in the last stretch
usually ends in the forced end-of-window flatten, paying the ~42 bps round
trip for nothing. On the dev window the only entry in the last 90 minutes
(a NVDA buy 66 bars before the end) lost $1.52 to the flatten, and blocking
it lifts the dev result from +$1.41 to +$2.93 with one fewer trade. The
cutoff is computed from the bar time in each batch (the rules state the
window is 1,440 one-minute bars), never from a wall clock.

Everything is integer arithmetic, so two runs on the same bars give the same
orders byte for byte; no clock, no random, no network, no files.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOLS = ("NVDAX", "QQQX", "SPYX", "TSLAX")
LOOKBACK = 15  # bars in the rolling high (15 minutes)
# Entry: close <= 15-bar high * 996/1000 (a 0.4% pullback) and close above
# the previous close (uptick confirmation).
DIP_NUM = 996
DIP_DEN = 1000
# Exit: close >= entry * 1010/1000 (+1.0% take) or <= entry * 985/1000
# (-1.5% stop).
TAKE_NUM = 1010
TAKE_DEN = 1000
STOP_NUM = 985
STOP_DEN = 1000
# Size: a quarter of equity per symbol (four symbols can be held at once).
ALLOC_BPS = 2500
MAX_SLIPPAGE_BPS = 100  # 1%, same as the house baselines
# No new entries in the final CUTOFF_BARS minutes of the window: the
# window is 1,440 one-minute bars (see the competition rules), so entries
# stop once the batch close time reaches first_close + (1440-90) minutes.
WINDOW_BARS = 1440
CUTOFF_BARS = 90

_state = {s: {"highs": [], "entry": 0, "prev_close": 0} for s in SYMBOLS}


def on_batch(state, batch):
    if state.warming_up:
        return []  # warm-up bars build history; orders on them are rejected
    fresh = {b["symbol"] for b in batch["bars"]}
    orders = []
    for symbol in SYMBOLS:
        if symbol not in fresh:
            continue  # no bar for this symbol this minute: nothing to decide
        bar = state.latest[symbol]
        close = int(bar["c"])
        st = _state[symbol]
        st["highs"].append(int(bar["h"]))
        if len(st["highs"]) > LOOKBACK:
            st["highs"].pop(0)

        held = state.positions.get(symbol)
        if held is not None:
            if close * TAKE_DEN >= st["entry"] * TAKE_NUM:
                orders.append({"side": "sell", "symbol": symbol, "qty": held.qty,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                st["entry"] = 0
            elif close * STOP_DEN <= st["entry"] * STOP_NUM:
                orders.append({"side": "sell", "symbol": symbol, "qty": held.qty,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                st["entry"] = 0
            st["prev_close"] = close
            continue

        if len(st["highs"]) < LOOKBACK:
            st["prev_close"] = close
            continue
        if state.t >= state.hello["first_close_ms"] + (WINDOW_BARS - CUTOFF_BARS) * 60000:
            st["prev_close"] = close
            continue  # final 90 minutes: no new entries (exits still run)
        high = max(st["highs"])
        if close * DIP_DEN <= high * DIP_NUM and close > st["prev_close"]:
            notional = state.equity * ALLOC_BPS // 10000
            room = state.weight_room(symbol)
            if room < notional:
                notional = room
            if notional > state.cash:
                notional = state.cash
            if notional >= 1_000_000:  # min notional 1 USDC
                st["entry"] = close
                orders.append({"side": "buy", "symbol": symbol,
                               "notional_quote_units": notional,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
        st["prev_close"] = close
    return orders


makefun_bars.run(on_batch)
