"""N-day low touch.

Rule: buy when today's low is the lowest low of the last n days, today included.
"""

ID = "E11"
NAME = "N-day low touch"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Donchian channel fade (classic), text citation only"
GRID = [dict(n=n) for n in (5, 10, 20)]


def signal(d, n):
    return d.low == d.low.rolling(n).min()
