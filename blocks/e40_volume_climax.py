"""Volume climax down day.

Rule: buy when volume is at least k times its 20-day average, the close is below the prior close,
and the close sits in the lower half of the day's range.
"""
from blocks.lib import ibs, sma

ID = "E40"
NAME = "volume climax down day"
UNIVERSE = "ALL23"
NEW = False
SOURCE = ("Campbell, Grossman & Wang 1993, \"Trading Volume and Serial Correlation in Stock Returns\", "
          "QJE 108(4): 905-939. https://econpapers.repec.org/RePEc:oup:qjecon:v:108:y:1993:i:4:p:905-939")
GRID = [dict(k=k) for k in (1.5, 2.0, 2.5)]


def signal(d, k):
    avg_vol = sma(d.volume, 20).shift(1)  # baseline ends at t-1 so today's volume does not count against itself
    return (d.volume > k * avg_vol) & (d.close < d.close.shift(1)) & (ibs(d) < 0.5)
