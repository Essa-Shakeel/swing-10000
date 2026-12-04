"""VIX RSI(2) high.

Rule: buy when the 2-day RSI of the VIX closes above a.
"""
from blocks.lib import col, rsi

ID = "E26"
NAME = "RSI(2) of VIX above a"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Connors & Alvarez 2009, VIX RSI(2) rule (text citation, no verified URL)"
GRID = [dict(a=a) for a in (85, 90, 95)]


def signal(d, a):
    return col(rsi(d.vix, 2) > a, None, d.close)
