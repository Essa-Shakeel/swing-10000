"""Internal bar strength low.

Rule: buy when the close sits in the bottom a of the day's high-low range.
"""
from blocks.lib import ibs

ID = "E08"
NAME = "IBS below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Pagonidis 2013, \"The IBS Effect: Mean Reversion in Equity ETFs\" (NAAIM) https://www.naaim.org/wp-content/uploads/2014/04/00V_Alexander_Pagonidis_The-IBS-Effect-Mean-Reversion-in-Equity-ETFs-1.pdf"
GRID = [dict(a=a) for a in (0.1, 0.2, 0.3)]


def signal(d, a):
    return ibs(d) < a
