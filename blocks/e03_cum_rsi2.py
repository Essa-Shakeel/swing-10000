"""Cumulative RSI(2).

Rule: buy when the sum of the last d daily RSI(2) readings is below a.
"""
from blocks.lib import rsi

ID = "E03"
NAME = "Sum of RSI(2) over d days below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, Cumulative RSI (book, \"Short Term Trading Strategies That Work\") https://www.amazon.co.uk/Short-Term-Trading-Strategies-That/dp/0981923909"
GRID = [dict(days=d, a=a) for d, a in ((2, 35), (2, 50), (3, 45), (3, 60))]


def signal(d, days, a):
    r2 = rsi(d.close, 2)
    return r2.rolling(days).sum() < a
