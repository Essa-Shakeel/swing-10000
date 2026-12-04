"""Short-term volatility spike with a 3-day decline.

Rule: buy when ATR(3) divided by ATR(20) is above k and the close is below the close 3 days earlier.
"""
from blocks.lib import atr

ID = "E29"
NAME = "ATR(3)/ATR(20) above k, 3-day decline"
UNIVERSE = "ALL23"
NEW = True
SOURCE = "new combination: Wilder ATR (1978) ratio with a 3-day close comparison; no claim of prior use"
GRID = [dict(k=k) for k in (1.3, 1.6, 2.0)]


def signal(d, k):
    ratio = atr(d, 3) / atr(d, 20)
    return (ratio > k) & (d.close < d.close.shift(3))
