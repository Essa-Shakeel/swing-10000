"""Wilder RSI(14) oversold.

Rule: buy when the 14-day RSI closes below a.
"""
from blocks.lib import rsi

ID = "E04"
NAME = "RSI(14) below a"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Wilder 1978, \"New Concepts in Technical Trading Systems\" (book) https://www.amazon.co.uk/New-Concepts-Technical-Trading-Systems/dp/0894590278"
GRID = [dict(a=a) for a in (30, 35, 40)]


def signal(d, a):
    return rsi(d.close, 14) < a
