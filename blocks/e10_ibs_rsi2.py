"""IBS low combined with RSI(2) oversold.

Rule: buy when IBS is below 0.2 and the 2-day RSI is below a.
"""
from blocks.lib import ibs, rsi

ID = "E10"
NAME = "IBS below 0.2 and RSI(2) below a"
UNIVERSE = "ALL23"
NEW = True
SOURCE = "Practitioner combination of E01 (RSI(2), Connors & Alvarez 2009) and E08 (IBS, Pagonidis 2013)"
GRID = [dict(a=a) for a in (10, 20, 30)]


def signal(d, a):
    return (ibs(d) < 0.2) & (rsi(d.close, 2) < a)
