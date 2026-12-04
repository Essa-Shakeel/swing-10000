"""Distance below the SMA in ATR units.

Rule: buy when (SMA(n) - close) / ATR(14) is above k.
"""
from blocks.lib import atr, sma

ID = "E20"
NAME = "below_sma_atr"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Practitioner (distance from mean in ATR units; no single citation)"
GRID = [dict(n=n, k=k) for n, k in ((5, 1.0), (5, 1.5), (10, 1.5), (10, 2.5))]


def signal(d, n, k):
    return (sma(d.close, n) - d.close) / atr(d, 14) > k
