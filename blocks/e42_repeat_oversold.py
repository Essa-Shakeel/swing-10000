"""Repeated RSI(2) oversold.

Rule: RSI(2) is below a today and was below a on at least k of the last five closes (t-4 to t).
"""
from blocks.lib import rsi

ID = "E42"
NAME = "RSI(2) oversold on k of 5 days"
UNIVERSE = "ALL23"
NEW = True
SOURCE = ("new combination: RSI(2) below a (Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\") "
          "with a count of oversold closes over the last five days")
GRID = [dict(a=10, k=2), dict(a=10, k=3), dict(a=20, k=3)]


def signal(d, a, k):
    low = rsi(d.close, 2) < a
    return low & (low.astype(int).rolling(5).sum() >= k)
