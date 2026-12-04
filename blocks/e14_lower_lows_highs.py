"""Lower highs and lower lows in a row.

Rule: buy when each of the last k days has both a lower high and a lower low than the day before.
"""

ID = "E14"
NAME = "Lower highs and lows"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (book) https://www.amazon.co.uk/dp/0981923909"
GRID = [dict(k=k) for k in (2, 3, 4)]


def signal(d, k):
    lower = ((d.high < d.high.shift(1)) & (d.low < d.low.shift(1))).astype(float)
    return lower.rolling(k).sum() == k
