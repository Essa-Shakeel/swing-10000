"""Lane stochastic oversold.

Rule: buy when the n-day stochastic %K closes below a.
"""
from blocks.lib import stoch

ID = "E05"
NAME = "Stoch(n) below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Lane stochastic oscillator (classic, no single primary citation)"
GRID = [dict(n=n, a=a) for n, a in ((5, 10), (5, 20), (14, 10), (14, 20))]


def signal(d, n, a):
    return stoch(d, n) < a
