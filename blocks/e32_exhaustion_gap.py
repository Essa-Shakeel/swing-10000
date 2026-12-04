"""Exhaustion gap after a three-day decline.

Rule: the close fell for the two days before today, and today opens more than k ATR below the prior close.
"""
from blocks.lib import gap_atr

ID = "E32"
NAME = "exhaustion_gap"
UNIVERSE = "RISK17"
NEW = True
SOURCE = ("New combination: three-day down close run (Connors & Alvarez 2009) "
          "plus an ATR-scaled gap-down (practitioner); no published source verified")
GRID = [dict(k=k) for k in (0.3, 0.6, 1.0)]


def signal(d, k):
    c = d.close
    run_down = (c.shift(1) < c.shift(2)) & (c.shift(2) < c.shift(3))
    return run_down & (gap_atr(d) < -k)
