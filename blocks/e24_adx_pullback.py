"""ADX trend pullback to the EMA(20) (Holy Grail).

Rule: ADX(14) above a, +DI above -DI, the low touches EMA(20), and the prior close was above EMA(20).
"""
from blocks.lib import adx, ema

ID = "E24"
NAME = "ADX trend pullback to EMA(20)"
UNIVERSE = "RISK17"
NEW = False
SOURCE = "Raschke & Connors 1995, \"Street Smarts\" (Holy Grail), adapted to next-open entry; book, no URL verified"
GRID = [dict(a=a) for a in (25, 30)]


def signal(d, a):
    c = d.close
    ema20 = ema(c, 20)
    adx_v, pdi, mdi = adx(d, 14)
    return (adx_v > a) & (pdi > mdi) & (d.low <= ema20) & (c.shift(1) > ema20.shift(1))
