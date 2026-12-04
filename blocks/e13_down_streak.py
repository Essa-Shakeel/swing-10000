"""Consecutive down closes.

Rule: buy when the close has fallen for k days in a row.
"""
from blocks.lib import streak

ID = "E13"
NAME = "Down streak"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (book) https://www.amazon.co.uk/dp/0981923909"
GRID = [dict(k=k) for k in (2, 3, 4, 5)]


def signal(d, k):
    return streak(d.close) <= -k
