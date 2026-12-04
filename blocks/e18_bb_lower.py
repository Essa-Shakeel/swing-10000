"""Close below the lower Bollinger band.

Rule: buy when the close is below SMA(n) - k x std(n).
"""
from blocks.lib import bbl

ID = "E18"
NAME = "bb_lower"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Bollinger 2001, \"Bollinger on Bollinger Bands\" (book) https://www.amazon.com/Bollinger-Bands-John/dp/0071373683"
GRID = [dict(n=n, k=k) for n, k in ((20, 2.0), (20, 1.5), (10, 2.0), (10, 1.5))]


def signal(d, n, k):
    return d.close < bbl(d.close, n, k)
