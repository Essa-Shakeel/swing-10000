"""Check entry blocks: every grid variant must run, return booleans, and not change when future data is removed.

    python check_block.py E01 E02     # specific blocks
    python check_block.py             # all blocks
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import engine as E
from blocks import filters_exits as FX
from blocks.lib import GROUPS

CUTS = ("2008-10-10", "2012-06-29", "2020-03-18")  # a crash day, a quiet month-end, a crash day


def blocks(ids=None):
    for p in sorted((Path(__file__).parent / "blocks").glob("e[0-9][0-9]_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        if not ids or m.ID in ids:
            yield p.stem, m


def as_bool(x, d):
    return x.reindex(index=d.idx, columns=E.TICKERS).fillna(False).astype(bool)


def lookahead_ok(fn, d):
    full = as_bool(fn(d), d)
    for cut in CUTS:
        t = E.truncate(d, cut)
        if not full[:cut].equals(as_bool(fn(t), t)):
            return False
    return True


def check(m, d):
    assert m.UNIVERSE in GROUPS, f"{m.ID}: unknown UNIVERSE {m.UNIVERSE}"
    uni = GROUPS[m.UNIVERSE]
    out = []
    for i, p in enumerate(m.GRID, 1):
        sig = m.signal(d, **p)
        assert isinstance(sig, pd.DataFrame), f"{m.ID} v{i}: signal must return a DataFrame"
        s = as_bool(sig, d)[uni]
        ok = lookahead_ok(lambda v: m.signal(v, **p), d)
        days = int(s.sum().median())
        # quick sanity on SPY (or the first ticker): RSI-free time exit, 5 days
        t = "SPY" if "SPY" in uni else uni[0]
        ex, net = E.exit_table(d.open[t].values, d.close[t].values, None, None, None, 5, 0, 0)
        taken = E.walk(np.flatnonzero(s[t].values), ex)
        wr = E.trade_stats(net[taken])["win_rate"]
        out.append(f"{m.ID} v{i} {p}: lookahead_ok={ok}  median signal days/ticker={days}  {t} 5-day win rate={wr:.2f}")
        assert ok, f"{m.ID} v{i} uses future data"
    return out


if __name__ == "__main__":
    d = E.load()
    for stem, m in blocks(set(sys.argv[1:])):
        print("\n".join(check(m, d)))
