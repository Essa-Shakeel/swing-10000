"""Inside day after a down close, with RSI(2) oversold.

Rule: today is an inside day, yesterday closed lower than the day before, and RSI(2) is below a.
"""
from blocks.lib import inside, rsi

ID = "E34"
NAME = "inside_day_oversold"
UNIVERSE = "ALL23"
NEW = True
SOURCE = ("New combination: Crabel 1990 (inside day) and Connors & Alvarez 2009 (RSI(2)); "
          "Crabel 1990 listing https://www.amazon.com/Trading-Short-Patterns-Opening-Breakout/dp/0934380171")
GRID = [dict(a=a) for a in (20, 35, 50)]


def signal(d, a):
    c = d.close
    return inside(d) & (c.shift(1) < c.shift(2)) & (rsi(c, 2) < a)
