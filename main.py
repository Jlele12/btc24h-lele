#!/usr/bin/env python3
"""Long-only RSI + Bollinger mean-reversion bot.

Entry (decided on a bar's close, filled at the next open): Wilder RSI(14)
below 30 and the close below the lower Bollinger band (30 bars, 2.5
population sigmas of the closes).  Exit: the whole position when RSI is above
70, or the position is worth 1.5% over its cost basis at the close, or 3%
under it.  Buys are full equity (max_weight allows 100%).  Deterministic:
float64 arithmetic only, no clock, no randomness.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
RSI_BARS = 14
RSI_ENTRY_BELOW = 20
RSI_EXIT_ABOVE = 70
BAND_BARS = 20
BAND_SIGMAS = 3.0
ROI = 0.008        # sell when worth >= cost * 1.008
STOP = -0.03       # sell when worth <= cost * 0.97
MAX_SLIPPAGE_BPS = 100

closes = []
gain = None
loss = None
first = []

K = 1.0 / RSI_BARS  # Wilder smoothing factor


def on_batch(state, batch):
    global gain, loss
    for bar in batch["bars"]:
        if bar["symbol"] != SYMBOL:
            continue
        c = float(bar["c"])
        if closes:
            ch = c - closes[-1]
            up = ch if ch > 0 else 0.0
            down = -ch if ch < 0 else 0.0
            if gain is None:
                first.append(ch)
                if len(first) == RSI_BARS:
                    gain = sum(x if x > 0 else 0.0 for x in first) / RSI_BARS
                    loss = sum(-x if x < 0 else 0.0 for x in first) / RSI_BARS
            else:
                gain += K * (up - gain)
                loss += K * (down - loss)
        closes.append(c)

    for f in batch.get("fills", []):
        print("FILL", f, file=sys.stderr)
    if state.warming_up:
        return []
    held = state.positions.get(SYMBOL)

    r = None
    if gain is not None:
        moved = gain + loss
        r = 50.0 if moved == 0 else 100.0 * gain / moved

    lower, _upper = bands(BAND_BARS, BAND_SIGMAS)

    if held is not None:
        value = state.value(SYMBOL, held.qty)
        if (r is not None and r > RSI_EXIT_ABOVE) or value >= held.cost * (1 + ROI) \
                or value <= held.cost * (1 + STOP):
            return [{
                "side": "sell",
                "symbol": SYMBOL,
                "qty": held.qty,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []

    if r is None or lower is None:
        return []
    if r < RSI_ENTRY_BELOW and closes[-1] < lower:
        notional = min(state.weight_room(SYMBOL), state.cash)
        if notional < 1_000_000:  # fees.min_notional_quote_units (u64 decimal string)
            return []
        return [{
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": notional,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    return []


def bands(n, k):
    """Lower and upper Bollinger bands of the last n closes, or (None, None)."""
    if len(closes) < n:
        return None, None
    w = closes[-n:]
    mean = sum(w) / n
    var = sum((x - mean) * (x - mean) for x in w) / n
    sd = var ** 0.5
    return mean - k * sd, mean + k * sd


if __name__ == "__main__":
    makefun_bars.run(on_batch)
