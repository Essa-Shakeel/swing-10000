"""Average internal bar strength low.

Rule: buy when the mean IBS over the last days days is below a.
"""
from blocks.lib import ibs

ID = "E09"
NAME = "Mean IBS over days below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "IBS practitioner variant"
GRID = [dict(days=days, a=a) for days, a in ((2, 0.2), (2, 0.3), (3, 0.3))]


def signal(d, days, a):
    return ibs(d).rolling(days).mean() < a
