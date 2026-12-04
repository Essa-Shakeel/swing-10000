"""RSI(3) and RSI(4) oversold.

Rule: buy when the n-day RSI closes below a, for (n, a) in (3,10), (3,20), (4,20), (4,30).
"""
from blocks.lib import rsi

ID = "E02"
NAME = "RSI(n) below a, n = 3 or 4"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"High Probability ETF Trading\" (book, RSI 3/4 variants) https://www.amazon.com/High-Probability-ETF-Trading-Professional/dp/0615297412"
GRID = [dict(n=n, a=a) for n, a in ((3, 10), (3, 20), (4, 20), (4, 30))]


def signal(d, n, a):
    return rsi(d.close, n) < a
