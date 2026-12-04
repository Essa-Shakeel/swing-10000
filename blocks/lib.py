"""Indicators and ticker groups shared by every entry block, filter and exit (definitions in SPEC.md, Conventions).

Every function takes DataFrames (dates x tickers) from the data view `d` (d.open, d.high, d.low, d.close,
d.volume, d.vix) and returns a DataFrame of the same shape. Everything at row t uses data through close t only.
"""
import numpy as np
import pandas as pd

CORE4 = ["SPY", "QQQ", "IWM", "DIA"]
SECT9 = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]
EQ16 = CORE4 + ["EFA", "EEM"] + SECT9 + ["VNQ"]
RISK17 = EQ16 + ["HYG"]
REL15 = [t for t in EQ16 if t != "SPY"]
DEF6 = ["TLT", "IEF", "LQD", "TIP", "GLD", "DBC"]
ALL23 = RISK17 + DEF6
GROUPS = {"CORE4": CORE4, "SECT9": SECT9, "EQ16": EQ16, "RISK17": RISK17, "REL15": REL15, "DEF6": DEF6,
          "ALL23": ALL23}


def wilder(x, n):
    return x.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def sma(x, n):
    return x.rolling(n).mean()


def ema(x, n):
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def std(x, n):
    return x.rolling(n).std()


def ret(c, n):
    return c / c.shift(n) - 1


def cc(c):
    return c / c.shift(1) - 1


def rsi(x, n):
    ch = x.diff()
    up, dn = wilder(ch.clip(lower=0), n), wilder(-ch.clip(upper=0), n)
    return 100 - 100 / (1 + up / dn)


def tr(d):
    pc = d.close.shift(1)
    return np.maximum(d.high - d.low, np.maximum((d.high - pc).abs(), (d.low - pc).abs()))


def atr(d, n=14):
    return wilder(tr(d), n)


def atr_pct(d, n=14):
    return atr(d, n) / d.close


def adx(d, n=14):
    """Returns (ADX, +DI, -DI), all Wilder."""
    up, dn = d.high.diff(), -d.low.diff()
    pdm = up.where((up > dn) & (up > 0), 0.0)
    mdm = dn.where((dn > up) & (dn > 0), 0.0)
    a = atr(d, n)
    pdi, mdi = 100 * wilder(pdm, n) / a, 100 * wilder(mdm, n) / a
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi)
    return wilder(dx, n), pdi, mdi


def bbl(c, n, k):
    return sma(c, n) - k * std(c, n)


def pctb(c, n, k):
    return (c - bbl(c, n, k)) / (2 * k * std(c, n))


def ibs(d):
    rng = d.high - d.low
    return ((d.close - d.low) / rng).where(rng > 0, 0.5).where(d.close.notna())


def hh(d, n):
    return d.high.rolling(n).max()


def ll(d, n):
    return d.low.rolling(n).min()


def maxc(c, n):
    return c.rolling(n).max()


def minc(c, n):
    return c.rolling(n).min()


def stoch(d, n):
    lo, hi = ll(d, n), hh(d, n)
    rng = hi - lo
    return (100 * (d.close - lo) / rng).where(rng > 0, 50.0).where(d.close.notna() & lo.notna())


def streak(c):
    """Signed count of consecutive up (+) or down (-) closes; 0 on an unchanged close."""
    s = np.sign(c.diff())

    def one(x):
        run = (x != x.shift()).cumsum()
        return x.groupby(run).cumsum()
    return s.apply(one)


def percent_rank(x, n):
    """Percent (0-100) of the prior n values below today's value."""
    return x.rolling(n + 1).apply(lambda w: 100.0 * (w[:-1] < w[-1]).mean(), raw=True)


def connors_rsi(c):
    return (rsi(c, 3) + rsi(streak(c), 2) + percent_rank(cc(c), 100)) / 3


def inside(d):
    return (d.high < d.high.shift(1)) & (d.low > d.low.shift(1))


def nr(d, n):
    rng = d.high - d.low
    return rng <= rng.rolling(n).min()


def gap_atr(d, n=14):
    """(O_t - C_{t-1}) / ATR(n)_{t-1}."""
    return (d.open - d.close.shift(1)) / atr(d, n).shift(1)


def col(x, ticker, like):
    """Broadcast one ticker's series (e.g. SPY, VIX) across the columns of `like`."""
    s = x[ticker] if isinstance(x, pd.DataFrame) else x
    return pd.DataFrame(np.repeat(s.values[:, None], like.shape[1], axis=1), index=like.index, columns=like.columns)
