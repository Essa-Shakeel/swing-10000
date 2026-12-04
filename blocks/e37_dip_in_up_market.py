"""Dip in an up market: RSI(2) oversold while SPY is up over 3 days.

Rule: buy when RSI(2) closes below a and SPY's 3-day return is positive.
"""
from blocks.lib import col, ret, rsi

ID = "E37"
NAME = "dip in up market"
UNIVERSE = "REL15"
NEW = True
SOURCE = ("New combination: RSI(2) below a (Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\") "
          "gated by SPY 3-day return > 0. No published source for the combination.")
GRID = [dict(a=a) for a in (5, 10, 20)]


def signal(d, a):
    spy_up = col(ret(d.close["SPY"], 3) > 0, None, d.close)
    seasoned = d.close.notna().cumsum() > 252
    return (rsi(d.close, 2) < a) & spy_up & seasoned
