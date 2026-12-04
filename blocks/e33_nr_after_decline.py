"""Narrow range inside a decline.

Rule: today's high-low range is the narrowest of the last n days, and the close is below the 5-day SMA and below the close three days ago.
"""
from blocks.lib import nr, sma

ID = "E33"
NAME = "nr_after_decline"
UNIVERSE = "ALL23"
NEW = True
SOURCE = ("New combination: Crabel 1990, Day Trading with Short Term Price Patterns and Opening Range Breakout "
          "(NR4/NR7), used as a pause after a decline; Crabel 1990 listing https://www.amazon.com/Trading-Short-Patterns-Opening-Breakout/dp/0934380171")
GRID = [dict(n=n) for n in (4, 7)]


def signal(d, n):
    c = d.close
    return nr(d, n) & (c < sma(c, 5)) & (c < c.shift(3))
