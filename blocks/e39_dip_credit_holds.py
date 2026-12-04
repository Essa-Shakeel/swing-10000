"""Equity sell-off that credit does not confirm.

Rule: buy when the 3-day return, in units of ATR%(14), is below -k and LQD closes above its 20-day SMA.
"""
from blocks.lib import atr_pct, col, ret, sma

ID = "E39"
NAME = "dip credit holds"
UNIVERSE = "EQ16"
NEW = True
SOURCE = ("New combination: 3-day return in ATR% units (Lehmann 1990, QJE; Jegadeesh 1990, JF (https://doi.org/10.1111/j.1540-6261.1990.tb05110.x): short-term "
          "reversal) gated by LQD above its 20-day SMA. No published source for the combination.")
GRID = [dict(k=k) for k in (1.0, 1.5, 2.0)]


def signal(d, k):
    sell_off = ret(d.close, 3) / atr_pct(d, 14) < -k
    lqd = d.close["LQD"]
    credit_holds = col(lqd > sma(lqd, 20), None, d.close)
    seasoned = d.close.notna().cumsum() > 252
    return sell_off & credit_holds & seasoned
