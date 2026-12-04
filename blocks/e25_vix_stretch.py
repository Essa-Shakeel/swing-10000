"""VIX stretch above its 10-day average.

Rule: buy when VIX is more than x above its 10-day simple average. The signal is broadcast to every ticker.
"""
from blocks.lib import col, sma

ID = "E25"
NAME = "VIX stretched above SMA(VIX,10)"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (VIX Stretches); book, no URL verified"
GRID = [dict(x=x) for x in (0.05, 0.10, 0.15, 0.20)]


def signal(d, x):
    stretched = d.vix > (1 + x) * sma(d.vix, 10)
    return col(stretched, None, d.close)
