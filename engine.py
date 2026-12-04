"""Swing 10000 engine.

A rule is entry signal x filter x exit config x ticker, long only, one position at a time.
Signals are read at the close of day t; the trade opens at the open of day t+1; exits are checked on
closes and filled at that close. Costs are charged per side by ticker tier.

Speed comes from two caches: for each (ticker, exit config) an exit table says, for every possible
signal day, when the trade would end and what it would earn; each rule then only walks its own signals.
"""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.stats import beta, kurtosis, norm, skew

TICKERS = ("SPY QQQ IWM DIA EFA EEM TLT IEF SHY LQD HYG TIP GLD DBC VNQ "
           "XLK XLF XLE XLV XLY XLP XLI XLB XLU").split()
DATA = Path(__file__).parent / "data"  # local cache, gitignored (Yahoo data is not redistributed)
IS_START, OOS_START, END = "2003-01-01", "2015-01-01", "2026-11-30"
TIER = {**dict.fromkeys("SPY QQQ IWM DIA".split(), "A"), **dict.fromkeys("SHY TIP DBC".split(), "C")}
COST = {"A": (1.0, 0.5), "B": (2.0, 1.0), "C": (3.0, 2.0)}  # bps per side: open auction (entry), close auction (exit)


def load():
    """Daily adjusted OHLCV for all tickers plus d.vix, as DataFrames indexed by trading day."""
    p = DATA / "daily.csv"
    if not p.exists():
        import yfinance as yf
        DATA.mkdir(exist_ok=True)
        yf.download(TICKERS + ["^VIX"], start="1993-01-01", end="2026-12-01", auto_adjust=True,
                    progress=False).to_csv(p)
    raw = pd.read_csv(p, header=[0, 1], index_col=0, parse_dates=True)
    days = raw["Close"]["SPY"].dropna().index
    f = {k: raw[k][TICKERS].reindex(days) for k in ("Open", "High", "Low", "Close", "Volume")}
    bad = (f["Open"] > f["High"]) | (f["Open"] < f["Low"])
    return SimpleNamespace(open=f["Open"].mask(bad), high=f["High"], low=f["Low"], close=f["Close"],
                           volume=f["Volume"], vix=raw["Close"]["^VIX"].reindex(days).ffill(), idx=days)


def truncate(d, cut):
    return SimpleNamespace(**{k: (v[:cut] if hasattr(v, "loc") else v[v <= pd.Timestamp(cut)])
                              for k, v in vars(d).items()})


def exit_table(o, c, sig_exit, target, stop, hold, cost_in, cost_out):
    """For every signal day i: exit day index and net return of a trade opened at o[i+1].

    o, c: float arrays; sig_exit: bool array (True on a day whose close triggers a signal exit) or None.
    Returns (exit_idx, net) with exit_idx = -1 where the trade cannot be opened or completed.
    """
    n = len(c)
    entry = np.r_[o[1:], np.nan]                                   # open of the next day
    cols = np.arange(hold)
    j = np.arange(n)[:, None] + 1 + cols[None, :]                  # day of each close checked
    valid = j < n
    jj = np.where(valid, j, n - 1)
    r = c[jj] / entry[:, None] - 1
    r[~valid] = np.nan
    hit = np.zeros_like(r, dtype=bool)
    if target is not None:
        hit |= r >= target
    if stop is not None:
        hit |= r <= -stop
    if sig_exit is not None:
        hit |= sig_exit[jj] & valid
    hit[:, -1] |= valid[:, -1]                                     # time stop
    h = np.argmax(hit, axis=1)
    ok = hit[np.arange(n), h] & np.isfinite(entry) & np.isfinite(r[np.arange(n), h])
    exit_idx = np.where(ok, np.arange(n) + 1 + h, -1)
    net = np.where(ok, r[np.arange(n), h] - cost_in - cost_out, np.nan)
    return exit_idx, net


def walk(signal_days, exit_idx):
    """Take signals in order, skipping any that arrive while a trade is open. Returns the taken signal days."""
    s = signal_days[exit_idx[signal_days] >= 0]
    if len(s) == 0:
        return s
    ex = exit_idx[s]
    nxt = np.searchsorted(s, ex, side="left")                     # first signal on or after the exit close
    taken, k, n = [], 0, len(s)
    nxt = nxt.tolist()
    while k < n:
        taken.append(k)
        k = nxt[k] if nxt[k] > k else k + 1
    return s[taken]


def trade_stats(net):
    """Win rate, expectancy, profit factor and friends for an array of net trade returns."""
    n = len(net)
    if n == 0:
        return {"trades": 0, "win_rate": np.nan, "exp_bps": np.nan, "pf": np.nan, "avg_win": np.nan,
                "avg_loss": np.nan, "worst": np.nan}
    w, lo = net[net > 0], net[net <= 0]
    gl = -lo.sum()
    return {"trades": n, "win_rate": len(w) / n, "exp_bps": net.mean() * 1e4,
            "pf": w.sum() / gl if gl > 0 else np.inf, "avg_win": w.mean() if len(w) else 0.0,
            "avg_loss": lo.mean() if len(lo) else 0.0, "worst": net.min()}


def win_rate_ci(wins, n, level=0.95):
    """Clopper-Pearson interval for a win rate."""
    a = (1 - level) / 2
    lo = beta.ppf(a, wins, n - wins + 1) if wins > 0 else 0.0
    hi = beta.ppf(1 - a, wins + 1, n - wins) if wins < n else 1.0
    return float(lo), float(hi)


def daily_returns(idx, close, open_, taken, exit_idx, cost_in, cost_out):
    """Daily return series of a rule: 100% in the ticker while a trade is open, flat otherwise."""
    n = len(idx)
    r = np.zeros(n)
    cc = np.r_[np.nan, close[1:] / close[:-1] - 1]
    for i in taken:                                              # only for the published rules
        e, x = i + 1, exit_idx[i]
        r[e] += close[e] / open_[e] - 1 - cost_in                # entry day: open to close
        if x > e:
            r[e + 1:x + 1] += cc[e + 1:x + 1]
        r[x] -= cost_out
    return pd.Series(r, index=idx)


def sharpe(r):
    s = r.std()
    return float(r.mean() / s * np.sqrt(252)) if s > 0 else 0.0


def psr(sr_d, sr0_d, n, sk, ku):
    den = np.sqrt(max(1 - sk * sr_d + (ku - 1) / 4 * sr_d ** 2, 1e-12))
    return float(norm.cdf((sr_d - sr0_d) * np.sqrt(n - 1) / den))


def dsr_threshold(sr_ds, n_trials):
    """Expected best daily Sharpe of n_trials skill-less rules (Bailey & Lopez de Prado 2014)."""
    g = 0.5772156649
    v = float(np.var(sr_ds, ddof=1))
    return np.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * np.e)))


def moments(r):
    return float(skew(r)), float(kurtosis(r, fisher=False))
