"""Big down day in ATR units.

Rule: buy when today's close-to-close change is below -k times the prior day's ATR%(14).
"""
from blocks.lib import atr_pct, cc

ID = "E17"
NAME = "big_down_day"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Classic practitioner rule (no single citation)"
GRID = [dict(k=k) for k in (1.0, 1.5, 2.0)]


def signal(d, k):
    return cc(d.close) < -k * atr_pct(d, 14).shift(1)
