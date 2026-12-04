"""First pullback after a new closing high.

Rule: the 63-day closing high was set in the last 10 days before today, and the close is at least k ATR(14) below it.
"""
from blocks.lib import atr, maxc

ID = "E23"
NAME = "Pullback from recent 63-day high"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Practitioner \"first pullback after a new high\"; no published URL"
GRID = [dict(k=k) for k in (1.5, 2.5, 3.5)]


def signal(d, k):
    c = d.close
    hi = maxc(c, 63)
    high_recent = c.shift(1) == hi
    for j in range(2, 11):
        high_recent |= c.shift(j) == hi
    return high_recent & ((hi - c) / atr(d, 14) >= k)
