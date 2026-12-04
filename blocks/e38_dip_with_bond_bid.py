"""Dip with a bond bid: RSI(2) oversold while TLT is up over 3 days.

Rule: buy when RSI(2) closes below a and TLT's 3-day return is positive.
"""
from blocks.lib import col, ret, rsi

ID = "E38"
NAME = "dip with bond bid"
UNIVERSE = "EQ16"
NEW = True
SOURCE = ("New combination: RSI(2) below a (Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\") "
          "gated by TLT 3-day return > 0 (flight-to-quality). No published source for the combination.")
GRID = [dict(a=a) for a in (10, 20, 30)]


def signal(d, a):
    tlt_up = col(ret(d.close["TLT"], 3) > 0, None, d.close)
    seasoned = d.close.notna().cumsum() > 252
    return (rsi(d.close, 2) < a) & tlt_up & seasoned
