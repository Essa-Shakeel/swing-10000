"""VIX at an n-day high on a down day of the traded ticker.

Rule: buy when the VIX close is the highest of the last n days and the ticker closes lower than the day before.
"""
from blocks.lib import col, maxc

ID = "E28"
NAME = "VIX at n-day high, ticker down"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Practitioner (Connors VIX reversal family), text citation, no verified URL"
GRID = [dict(n=n) for n in (10, 20, 50)]


def signal(d, n):
    vix_high = maxc(d.vix, n) == d.vix
    return col(vix_high, None, d.close) & (d.close < d.close.shift(1))
