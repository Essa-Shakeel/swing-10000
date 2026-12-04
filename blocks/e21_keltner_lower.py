"""Keltner lower channel.

Rule: buy when the close is below EMA(20) minus k times ATR(10).
"""
from blocks.lib import atr, ema

ID = "E21"
NAME = "Keltner lower channel"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Keltner 1960, \"How to Make Money in Commodities\" (channel), modern ATR form; book, no URL verified"
GRID = [dict(k=k) for k in (1.5, 2.0, 2.5)]


def signal(d, k):
    return d.close < ema(d.close, 20) - k * atr(d, 10)
