"""Closes below SMA(5) on consecutive days.

Rule: buy when the close has been below SMA(5) on each of the last k days.
"""
from blocks.lib import sma

ID = "E22"
NAME = "Closes below SMA(5) for k days"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Practitioner, mirror of the Connors SMA(5) exit; no published URL"
GRID = [dict(k=k) for k in (3, 4, 5)]


def signal(d, k):
    below = (d.close < sma(d.close, 5)).astype(int)
    return below.rolling(k).sum() == k
