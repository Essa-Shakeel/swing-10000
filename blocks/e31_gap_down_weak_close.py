"""Unfilled gap down closing weak.

Rule: the open gaps down by more than k ATR from the prior close and the close is at or below the open.
"""
from blocks.lib import gap_atr

ID = "E31"
NAME = "gap_down_weak_close"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Practitioner rule (unfilled gap down); no published source verified"
GRID = [dict(k=k) for k in (0.5, 1.0, 1.5)]


def signal(d, k):
    return (gap_atr(d) < -k) & (d.close <= d.open)
