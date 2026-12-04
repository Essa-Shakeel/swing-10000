"""Sector laggard: one of the k weakest sector ETFs over the last n days.

Rule: buy a sector ETF when its n-day return ranks among the k lowest of the nine SPDR sector ETFs that day.
"""
from blocks.lib import SECT9, ret

ID = "E36"
NAME = "sector laggard"
UNIVERSE = "SECT9"
NEW = False
SOURCE = ("Lehmann 1990, \"Fads, Martingales, and Market Efficiency\" (QJE 105(1)), "
          "https://www.jstor.org/stable/2937816: cross-sectional short-term reversal, applied to sectors")
GRID = [dict(n=n, k=k) for n, k in ((3, 1), (5, 1), (5, 2), (10, 1))]


def signal(d, n, k):
    sect = d.close[SECT9]
    # ranks use the sector columns only; a missing sector drops out of the ranking
    rank = ret(sect, n).rank(axis=1, ascending=True, na_option="keep")
    seasoned = sect.notna().cumsum() > 252
    return ((rank <= k) & seasoned).reindex(columns=d.close.columns, fill_value=False)
