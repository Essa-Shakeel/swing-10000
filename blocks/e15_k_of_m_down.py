"""At least k down closes in the last m days.

Rule: buy when at least k of the last m daily closes were lower than the close before them.
"""

ID = "E15"
NAME = "k of m down closes"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"High Probability ETF Trading\", MDD (book) https://www.amazon.com/High-Probability-ETF-Trading-Professional/dp/0615297412"
GRID = [dict(k=4, m=5), dict(k=5, m=6), dict(k=6, m=8)]


def signal(d, k, m):
    down = (d.close < d.close.shift(1)).astype(float)
    return down.rolling(m).sum() >= k
