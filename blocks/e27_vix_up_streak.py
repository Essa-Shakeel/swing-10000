"""VIX up-streak on a down day of the traded ticker.

Rule: buy when the VIX has closed up k days in a row and the ticker closes lower than the day before.
"""
from blocks.lib import col, streak

ID = "E27"
NAME = "VIX up k days, ticker down"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Practitioner (Connors VIX family), text citation, no verified URL"
GRID = [dict(k=k) for k in (2, 3, 4)]


def signal(d, k):
    vix_up = streak(d.vix.to_frame("VIX"))["VIX"] >= k
    return col(vix_up, None, d.close) & (d.close < d.close.shift(1))
