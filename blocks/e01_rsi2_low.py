"""RSI(2) oversold.

Rule: buy when the 2-day RSI closes below a.
"""
from blocks.lib import rsi

ID = "E01"
NAME = "RSI(2) below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (book) https://www.amazon.co.uk/Short-Term-Trading-Strategies-That/dp/0981923909"
GRID = [dict(a=a) for a in (5, 10, 15, 25)]


def signal(d, a):
    return rsi(d.close, 2) < a
