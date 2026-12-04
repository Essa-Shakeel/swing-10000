"""N-day drop in ATR units.

Rule: buy when the n-day return divided by ATR%(14) is below -k.
"""
from blocks.lib import atr_pct, ret

ID = "E16"
NAME = "nday_drop_atr"
UNIVERSE = "ALL23"
NEW = False
SOURCE = ("Lehmann 1990, \"Fads, Martingales, and Market Efficiency\" (QJE) https://www.jstor.org/stable/2937816; "
          "Jegadeesh 1990, \"Evidence of Predictable Behavior of Security Returns\" (JF) https://doi.org/10.1111/j.1540-6261.1990.tb05110.x")
GRID = [dict(n=n, k=k) for n, k in ((2, 1.5), (3, 2.0), (5, 2.5), (5, 3.5))]


def signal(d, n, k):
    return ret(d.close, n) / atr_pct(d, 14) < -k
