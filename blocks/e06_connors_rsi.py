"""ConnorsRSI oversold.

Rule: buy when ConnorsRSI closes below a.
"""
from blocks.lib import connors_rsi

ID = "E06"
NAME = "ConnorsRSI below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors, Alvarez & Radtke 2012, \"An Introduction to ConnorsRSI\" https://alvarezquanttrading.com/wp-content/uploads/2016/05/ConnorsRSIGuidebook.pdf"
GRID = [dict(a=a) for a in (10, 15, 20)]


def signal(d, a):
    return connors_rsi(d.close) < a
