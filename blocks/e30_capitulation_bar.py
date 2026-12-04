"""Wide-range down bar closing near its low.

Rule: buy when the true range is above k times the prior ATR(14), the close is below the prior close, and IBS is below 0.25.
"""
from blocks.lib import atr, ibs, tr

ID = "E30"
NAME = "Wide-range down bar, IBS below 0.25"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Practitioner (wide-range bar closing on its low), text citation, no verified URL"
GRID = [dict(k=k) for k in (1.5, 2.0, 2.5)]


def signal(d, k):
    wide = tr(d) > k * atr(d, 14).shift(1)
    down = d.close < d.close.shift(1)
    return wide & down & (ibs(d) < 0.25)
