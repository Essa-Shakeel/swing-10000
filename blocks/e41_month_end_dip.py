"""Month-end dip.

Rule: the day is one of the last three trading days of its month and RSI(2) is below a.
"""
from functools import lru_cache

import pandas as pd

from blocks.lib import col, rsi

ID = "E41"
NAME = "month-end RSI(2) dip"
UNIVERSE = "EQ16"
NEW = True
SOURCE = ("new combination: turn-of-the-month effect (Ariel 1987; Lakonishok & Smidt 1988, https://www.jstor.org/stable/2962097) "
          "plus the RSI(2) dip of Connors & Alvarez 2009")
GRID = [dict(a=a) for a in (15, 30, 50)]

# The session calendar is built from NYSE holiday rules instead of read from d.idx. A cut inside the last
# days of a month would otherwise change which days count as the last three. Matches data/daily.csv 1993-2026.
_SPECIAL_CLOSES = pd.to_datetime(["1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14",
                                  "2004-06-11", "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05",
                                  "2025-01-09"])


def _easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return pd.Timestamp(y, month, (h + l - 7 * m + 114) % 31 + 1)


def _nth_weekday(y, month, weekday, n):
    first = pd.Timestamp(y, month, 1)
    return first + pd.Timedelta(days=(weekday - first.dayofweek) % 7 + 7 * (n - 1))


def _last_weekday(y, month, weekday):
    last = pd.Timestamp(y, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.dayofweek - weekday) % 7)


def _observed(day):
    # NYSE: a Saturday holiday closes the Friday before, except New Year's; a Sunday holiday closes the Monday.
    if day.dayofweek == 5:
        return None if day.month == 1 else day - pd.Timedelta(days=1)
    if day.dayofweek == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(y):
    fixed = [pd.Timestamp(y, 1, 1), pd.Timestamp(y, 7, 4), pd.Timestamp(y, 12, 25)]
    if y >= 2022:
        fixed.append(pd.Timestamp(y, 6, 19))
    out = [o for o in map(_observed, fixed) if o is not None]
    if y >= 1998:
        out.append(_nth_weekday(y, 1, 0, 3))
    out += [_nth_weekday(y, 2, 0, 3), _easter(y) - pd.Timedelta(days=2), _last_weekday(y, 5, 0),
            _nth_weekday(y, 9, 0, 1), _nth_weekday(y, 11, 3, 4)]
    return out


@lru_cache(maxsize=1)
def _sessions():
    days = pd.bdate_range("1990-01-01", "2032-12-31")
    closed = set(_SPECIAL_CLOSES)
    for y in range(1990, 2033):
        closed.update(_holidays(y))
    return days[~days.isin(list(closed))]


def _last_three(idx):
    s = _sessions()
    from_end = pd.Series(1, index=s).groupby(s.to_period("M")).cumcount(ascending=False)
    flag = pd.Series(from_end.values < 3, index=s)
    return flag.reindex(idx).fillna(False).astype(bool)


def signal(d, a):
    return col(_last_three(d.idx), None, d.close) & (rsi(d.close, 2) < a)
