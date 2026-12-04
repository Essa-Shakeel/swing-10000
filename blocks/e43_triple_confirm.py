"""Lower Bollinger band, low IBS and two down closes.

Rule: close is below the lower Bollinger band BBL(20,k), IBS is below 0.3, and the last two daily moves were both down.
"""
from blocks.lib import bbl, ibs

ID = "E43"
NAME = "lower band, low IBS, two down closes"
UNIVERSE = "ALL23"
NEW = True
SOURCE = ("new combination: Bollinger lower band (Bollinger, 20-day SMA minus k std), IBS (Pagonidis 2013), "
          "and a two-day down streak")
GRID = [dict(k=k) for k in (1.0, 1.5, 2.0)]


def signal(d, k):
    c = d.close
    two_down = (c < c.shift(1)) & (c.shift(1) < c.shift(2))
    return (c < bbl(c, 20, k)) & (ibs(d) < 0.3) & two_down
