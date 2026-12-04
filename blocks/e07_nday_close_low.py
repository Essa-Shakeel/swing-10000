"""Lowest close of the last n days.

Rule: buy when today's close is the lowest close of the last n days, today included.
"""
from blocks.lib import minc

ID = "E07"
NAME = "Close is lowest of n days"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Connors & Alvarez 2009, Double 7's (entry leg); strategy page https://alvarezquanttrading.com/blog/double-7s-strategy/"
GRID = [dict(n=n) for n in (5, 7, 10)]


def signal(d, n):
    return d.close == minc(d.close, n)
