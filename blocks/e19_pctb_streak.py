"""%b low on consecutive days.

Rule: buy when %b(5,1) is below a on each of the last days days.
"""
from blocks.lib import pctb

ID = "E19"
NAME = "pctb_streak"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"High Probability ETF Trading\" (book, %b strategy) https://www.amazon.com/High-Probability-ETF-Trading-Professional/dp/0615297412"
GRID = [dict(days=days, a=a) for days, a in ((2, 0.2), (3, 0.2), (2, 0.0))]


def signal(d, days, a):
    low = (pctb(d.close, 5, 1) < a).astype(float)
    return low.rolling(days).sum() == days
