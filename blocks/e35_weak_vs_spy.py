"""Underperformance versus SPY in volatility units.

Rule: the n-day return minus the n-day SPY return is below -k times the 14-day ATR% of the ticker.
"""
from blocks.lib import atr_pct, col, ret

ID = "E35"
NAME = "weak_vs_spy"
UNIVERSE = "REL15"
NEW = False
SOURCE = ("Gatev, Goetzmann & Rouwenhorst 2006, \"Pairs Trading: Performance of a Relative-Value Arbitrage Rule\" "
          "(Review of Financial Studies); relative-value reversal in volatility units. OUP page https://academic.oup.com/rfs/article/19/3/797/1646694")
GRID = [dict(n=n, k=k) for n, k in ((3, 1.0), (5, 1.5), (5, 2.5), (10, 2.5))]


def signal(d, n, k):
    c = d.close
    spy_ret = col(ret(c["SPY"], n), None, c)
    return (ret(c, n) - spy_ret) < -k * atr_pct(d)
