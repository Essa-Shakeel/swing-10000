"""Swing 10000 runner, in two passes so the kept list is fixed before any out-of-sample number is read.

    python run.py gate     # 2003-2014 only: test all candidates, apply the gate, drop duplicates, rank, freeze
    git commit             # commit results/kept_ids.txt before the next step
    python run.py oos      # 2015-2026: score the frozen list, baselines, 2x costs, Deflated Sharpe, report
"""
import hashlib
import importlib.util
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

import engine as E
from blocks import filters_exits as FX
from blocks.lib import GROUPS, atr_pct

ROOT = Path(__file__).parent
OUT = ROOT / "results"
N_EXPECTED = 851_220
MIN_IS_TRADES, MIN_WR, PUBLISH = 50, 0.75, 10_000
CAP_BLOCK_TICKER, CAP_M = 30, 2_000


# ---------------------------------------------------------------- set-up shared by both passes
def blocks():
    out = []
    for p in sorted((ROOT / "blocks").glob("e[0-9][0-9]_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.append(m)
    return out


def costs(t, mult=1.0):
    a, b = E.COST[E.TIER.get(t, "B")]
    return a / 1e4 * mult, b / 1e4 * mult


def bounds(idx):
    pos = lambda s: int(np.searchsorted(idx.values, np.datetime64(s)))
    return {"PRE": (0, pos(E.IS_START)), "IS": (pos(E.IS_START), pos(E.OOS_START)), "OOS": (pos(E.OOS_START), len(idx))}


def payloads(d, mods):
    """One payload per ticker: prices, ATR%, eligibility, signal exits, filters and every entry variant."""
    atrp = atr_pct(d)
    first = d.close.notna().idxmax()
    filt = {k: f(d).reindex(columns=E.TICKERS).fillna(False).values for k, (_, f) in FX.FILTERS.items()}
    sexit = {k: f(d).reindex(columns=E.TICKERS).fillna(False).values for k, f in FX.SIGNAL_EXITS.items()}
    entries = {}
    for m in mods:
        for v, p in enumerate(m.GRID, 1):
            entries[(m.ID, v)] = (m.signal(d, **p).reindex(index=d.idx, columns=E.TICKERS).fillna(False)
                                  .astype(bool).values, GROUPS[m.UNIVERSE])
    out = {}
    for j, t in enumerate(E.TICKERS):
        if t == "SHY":
            continue  # never traded: its round-trip cost is about a day of its volatility
        start = d.idx.get_loc(first[t]) + 252
        elig = np.zeros(len(d.idx), bool)
        elig[start:] = True
        elig &= atrp[t].notna().values & d.close[t].notna().values
        out[t] = {
            "o": d.open[t].values, "c": d.close[t].values, "atrp": atrp[t].values, "elig": elig,
            "sexit": {k: v[:, j] for k, v in sexit.items()}, "filters": {k: v[:, j] for k, v in filt.items()},
            "entries": {k: v[:, j] for k, (v, uni) in entries.items() if t in uni},
        }
    return out


def exit_table(pl, t, xid, mult=1.0):
    sig, tp, sl, hold, _ = FX.EXITS[xid]
    a = pl["atrp"][:, None]
    return E.exit_table(pl["o"], pl["c"], pl["sexit"][sig] if sig else None, None if tp is None else tp * a,
                        None if sl is None else sl * a, hold, *costs(t, mult))


def candidates(t, pl):
    for (bid, v) in pl["entries"]:
        for fid in FX.FILTERS:
            if t == "SPY" and fid == "F03":
                continue  # identical to F01 on SPY
            for xid in FX.EXITS:
                yield f"{bid}v{v}-{fid}-{xid}-{t}", (bid, v), fid, xid


def _stats(net):
    n = len(net)
    if n == 0:
        return 0, 0, np.nan, np.nan
    return n, int((net > 0).sum()), float(net.mean()), float(net.std(ddof=1)) if n > 1 else np.nan


def work(job):
    """Evaluate every candidate on one ticker for one sample. Returns rows and, for gate passers, entry days."""
    t, pl, sample, bnd, keep_trades = job
    lo, hi = bnd[sample]
    rows, trades = [], {}
    for xid in FX.EXITS:
        ex, net = exit_table(pl, t, xid)
        for (bid, v), ent in pl["entries"].items():
            base = ent & pl["elig"]
            for fid, fil in pl["filters"].items():
                if t == "SPY" and fid == "F03":
                    continue
                taken = E.walk(np.flatnonzero(base & fil), ex)
                sel = taken[(taken + 1 >= lo) & (taken + 1 < hi)]   # a trade belongs to its entry date
                n, w, mean, sd = _stats(net[sel])
                cid = f"{bid}v{v}-{fid}-{xid}-{t}"
                rows.append((cid, n, w, mean, sd))
                if keep_trades and n >= MIN_IS_TRADES and w / n >= MIN_WR and mean > 0:
                    trades[cid] = sel
    return rows, trades


def run_all(pls, sample, bnd, keep_trades):
    jobs = [(t, pl, sample, bnd, keep_trades) for t, pl in pls.items()]
    with Pool(min(len(jobs), 20)) as pool:
        res = pool.map(work, jobs)
    rows = [r for rs, _ in res for r in rs]
    trades = {k: v for _, tr in res for k, v in tr.items()}
    df = pd.DataFrame(rows, columns=["id", "trades", "wins", "mean", "sd"])
    df["win_rate"] = df.wins / df.trades.replace(0, np.nan)
    df["t_stat"] = df["mean"] / df.sd * np.sqrt(df.trades)
    return df, trades


def parse(df):
    p = df.id.str.extract(r"^(?P<block>E\d+)v(?P<variant>\d+)-(?P<filter>F\d+)-(?P<exit>X\d+)-(?P<ticker>\w+)$")
    return pd.concat([df, p], axis=1)


# ---------------------------------------------------------------- pass 1: gate
def jaccard_groups(sets, n_days, thr=0.9):
    """Greedy clustering in the given order: a rule joins the first earlier representative with Jaccard >= thr."""
    keys = list(sets)
    if not keys:
        return {}
    m = np.zeros((len(keys), n_days), np.float32)
    for i, k in enumerate(keys):
        m[i, sets[k]] = 1
    inter = m @ m.T
    size = m.sum(axis=1)
    jac = inter / (size[:, None] + size[None, :] - inter)
    rep, out = [], {}
    for i, k in enumerate(keys):
        hit = next((r for r in rep if jac[i, r] >= thr), None)
        if hit is None:
            rep.append(i)
            out[k] = k
        else:
            out[k] = keys[hit]
    return out


def gate():
    d = E.load()
    mods = blocks()
    pls = payloads(d, mods)
    n_cand = sum(1 for t, pl in pls.items() for _ in candidates(t, pl))
    print(f"candidates: {n_cand:,}")
    assert n_cand == N_EXPECTED, f"grid gives {n_cand:,}, SPEC says {N_EXPECTED:,}"
    bnd = bounds(d.idx)
    df, trades = run_all(pls, "IS", bnd, keep_trades=True)
    df = parse(df)
    df["exit_flag"] = df.exit.map(lambda x: FX.EXITS[x][4])
    df["kept_raw"] = (df.trades >= MIN_IS_TRADES) & (df.win_rate >= MIN_WR) & (df["mean"] > 0)
    p = df[df.kept_raw].copy()
    print(f"raw passers: {len(p):,}")
    # exact duplicates: same ticker and identical trade list; keep the simplest (filter none, fewest exit legs)
    legs = p.exit.map(lambda x: sum(v is not None for v in FX.EXITS[x][:3]))
    p["simplicity"] = (p["filter"] != "F00").astype(int) * 10 + legs
    p["key"] = p.ticker + "|" + p.id.map(lambda k: hashlib.md5(trades[k].tobytes()).hexdigest())
    p = p.sort_values(["simplicity", "id"])
    p["alias_of"] = p.groupby("key").id.transform("first")
    aliases = p[p.id != p.alias_of][["id", "alias_of"]]
    p = p[p.id == p.alias_of]
    # rank by in-sample t-statistic, then near duplicates (same ticker and exit, entry-date Jaccard >= 0.9)
    p = p.sort_values(["t_stat", "trades", "id"], ascending=[False, False, True])
    keep = []
    for (t, x), g in p.groupby(["ticker", "exit"], sort=False):
        grp = jaccard_groups({k: trades[k] for k in g.id}, len(d.idx))
        keep += [k for k, r in grp.items() if k == r]
    p = p[p.id.isin(keep)]
    p["cluster"] = ""
    for t, g in p.groupby("ticker", sort=False):
        grp = jaccard_groups({k: trades[k] for k in g.id}, len(d.idx))
        p.loc[g.index, "cluster"] = g.id.map(grp)
    print(f"after duplicates: {len(p):,}  entry clusters: {p.cluster.nunique():,}")
    if len(p) > PUBLISH:
        taken, per, m_count = [], {}, 0
        for _, r in p.iterrows():
            k = (r.block, r.ticker)
            is_m = "M" in r.exit_flag
            if per.get(k, 0) >= CAP_BLOCK_TICKER or (is_m and m_count >= CAP_M):
                continue
            taken.append(r.id)
            per[k] = per.get(k, 0) + 1
            m_count += is_m
            if len(taken) == PUBLISH:
                break
        p = p[p.id.isin(taken)]
    p["rank"] = np.arange(1, len(p) + 1)
    OUT.mkdir(exist_ok=True)
    (OUT / "kept_ids.txt").write_text("\n".join(p.id) + "\n", encoding="utf-8")
    p.drop(columns=["key", "simplicity", "kept_raw"]).to_csv(OUT / "kept_is.csv", index=False, float_format="%.6g")
    aliases.to_csv(OUT / "aliases.csv", index=False)
    df[["id", "trades", "win_rate", "mean", "t_stat"]].to_csv(OUT / "all_candidates_is.csv.gz", index=False,
                                                             float_format="%.4g")
    summary = {"candidates": n_cand, "raw_passers": int(df.kept_raw.sum()), "after_duplicates": len(keep),
               "published": len(p), "clusters": int(p.cluster.nunique()),
               "data_sha256": hashlib.sha256((E.DATA / "daily.csv").read_bytes()).hexdigest()}
    pd.Series(summary).to_csv(OUT / "gate_summary.csv", header=False)
    print(summary)


# ---------------------------------------------------------------- pass 2: out-of-sample
def wilson(w, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = w / n
    mid, half = p + z * z / (2 * n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def sample_metrics(net, taken, ex, pl, lo, hi, cin, cout):
    """Every per-sample column from SPEC.md for one rule (trades already restricted to this sample)."""
    n, w = len(net), int((net > 0).sum())
    o, c, low = pl["o"], pl["c"], pl["l"]
    out = {"trades": n, "win_rate": w / n if n else np.nan}
    out["wr_lo"], out["wr_hi"] = wilson(w, n)
    if n == 0:
        return out
    wins, losses = net[net > 0], net[net <= 0]
    gl = -losses.sum()
    out.update({"exp_bps": net.mean() * 1e4, "median_bps": float(np.median(net)) * 1e4,
                "avg_win": wins.mean() if len(wins) else 0.0, "avg_loss": losses.mean() if len(losses) else 0.0,
                "pf": wins.sum() / gl if gl > 0 else np.inf, "worst": net.min(),
                "hold_days": float(np.mean(ex[taken] - taken))})
    out["payoff"] = abs(out["avg_win"] / out["avg_loss"]) if out["avg_loss"] else np.inf
    out["worst_low"] = min(low[i + 1:ex[i] + 1].min() / o[i + 1] - 1 for i in taken)
    r = np.zeros(hi - lo)  # daily mark-to-market, flat when out
    cc = np.r_[np.nan, c[1:] / c[:-1] - 1]
    for i, x in zip(taken, ex[taken]):
        e = i + 1
        r[e - lo] += c[e] / o[e] - 1 - cin
        if x > e:
            r[e + 1 - lo:min(x, hi - 1) + 1 - lo] += cc[e + 1:min(x, hi - 1) + 1]
        if x < hi:
            r[x - lo] -= cout                                   # close-auction cost on the exit day
    eq = np.cumprod(1 + r)
    out.update({"in_market": float((r != 0).mean()), "max_dd": float((eq / np.maximum.accumulate(eq) - 1).min()),
                "sharpe": E.sharpe(pd.Series(r))})
    out["_sr_d"], out["_n"] = out["sharpe"] / np.sqrt(252), len(r)
    out["_skew"], out["_kurt"] = E.moments(r) if r.std() > 0 else (0.0, 3.0)
    return out


def detail(job):
    """Full IS, OOS and PRE metrics (1x and 2x costs) for the kept rules on one ticker."""
    t, pl, rules, bnd = job
    rows, tables = [], {}
    for cid, (bid, v), fid, xid in rules:
        row = {"id": cid}
        for mult, tag in ((1.0, ""), (2.0, "_2x")):
            if (xid, mult) not in tables:
                tables[(xid, mult)] = exit_table(pl, t, xid, mult)
            ex, net = tables[(xid, mult)]
            taken = E.walk(np.flatnonzero(pl["entries"][(bid, v)] & pl["elig"] & pl["filters"][fid]), ex)
            for s, (lo, hi) in bnd.items():
                sel = taken[(taken + 1 >= lo) & (taken + 1 < hi)]
                if tag:  # at 2x costs only the headline numbers
                    n = len(sel)
                    row[f"{s}_win_rate{tag}"] = (net[sel] > 0).mean() if n else np.nan
                    row[f"{s}_exp_bps{tag}"] = net[sel].mean() * 1e4 if n else np.nan
                    continue
                for k, val in sample_metrics(net[sel], sel, ex, pl, lo, hi, *costs(t)).items():
                    row[f"{s}_{k}"] = val
        rows.append(row)
    return rows


def baselines(pls, bnd):
    """Buy at every eligible open with each exit and no signal: the win rate an exit gives on its own."""
    rows = []
    for t, pl in pls.items():
        for xid in FX.EXITS:
            ex, net = exit_table(pl, t, xid)
            for s, (lo, hi) in bnd.items():
                days = np.flatnonzero(pl["elig"])
                days = days[(days + 1 >= lo) & (days + 1 < hi) & (ex[days] >= 0)]
                r = net[days]
                rows.append({"ticker": t, "exit": xid, "sample": s, "base_wr": (r > 0).mean() if len(r) else np.nan,
                             "base_exp_bps": r.mean() * 1e4 if len(r) else np.nan})
    return pd.DataFrame(rows)


def status(r):
    if r.OOS_trades < 20:
        return "too_few"
    if r.OOS_exp_bps <= 0:
        return "failed"
    if r.OOS_win_rate >= MIN_WR:
        return "held"
    return "within_noise" if r.OOS_wr_hi >= MIN_WR else "faded"


def group_rules(frame):
    """{ticker: [(id, (block, variant), filter, exit), ...]} from a frame with parsed id columns."""
    out = {}
    for r in frame.itertuples():
        out.setdefault(r.ticker, []).append((r.id, (r.block, int(r.variant)), r.filter, r.exit))
    return out


def oos():
    kept = pd.read_csv(OUT / "kept_is.csv")
    d = E.load()
    pls = payloads(d, blocks())
    for t, pl in pls.items():
        pl["l"] = d.low[t].values
    bnd = bounds(d.idx)
    # every candidate's OOS win rate, for the control comparison (kept vs not kept)
    allc, _ = run_all(pls, "OOS", bnd, keep_trades=False)
    allc = parse(allc)
    allc["kept"] = allc.id.isin(kept.id)
    # full metrics for the kept rules
    by_t = group_rules(kept)
    with Pool(min(len(by_t), 20)) as pool:
        res = pool.map(detail, [(t, pls[t], rules, bnd) for t, rules in by_t.items()])
    det = pd.DataFrame([r for rs in res for r in rs])
    df = kept[["id", "rank", "block", "variant", "filter", "exit", "ticker", "exit_flag", "cluster"]].merge(det, on="id")
    base = baselines(pls, bnd)
    for s in ("IS", "OOS"):
        b = base[base["sample"] == s].rename(columns={"base_wr": f"{s}_base_wr", "base_exp_bps": f"{s}_base_exp_bps"})
        df = df.merge(b.drop(columns="sample"), on=["ticker", "exit"], how="left")
        df[f"{s}_wr_edge"] = df[f"{s}_win_rate"] - df[f"{s}_base_wr"]
        df[f"{s}_exp_edge_bps"] = df[f"{s}_exp_bps"] - df[f"{s}_base_exp_bps"]
    df["oos_status"] = df.apply(status, axis=1)
    df["cost_fragile"] = df["OOS_exp_bps_2x"] <= 0
    # held AND better than buying on random days with the same exit, on both win rate and profit per trade
    df["beat_baseline"] = (df.oos_status == "held") & (df.OOS_wr_edge > 0) & (df.OOS_exp_edge_bps > 0)
    # Deflated Sharpe: N = every candidate; V estimated from a random sample of candidates' OOS daily Sharpe
    live = allc[allc.trades >= 2]
    by_t = group_rules(live.sample(min(20_000, len(live)), random_state=7))
    with Pool(min(len(by_t), 20)) as pool:
        res = pool.map(detail, [(t, pls[t], rules, bnd) for t, rules in by_t.items()])
    v_sr = np.array([r["OOS__sr_d"] for rs in res for r in rs if np.isfinite(r.get("OOS__sr_d", np.nan))])
    sr0 = E.dsr_threshold(v_sr, N_EXPECTED)  # variance estimated from a random 20,000 of the candidates
    df["OOS_dsr"] = [E.psr(r.OOS__sr_d, sr0, r.OOS__n, r.OOS__skew, r.OOS__kurt)
                     if np.isfinite(r.OOS__sr_d) else np.nan for _, r in df.iterrows()]
    df.drop(columns=[c for c in df if "__" in c]).to_csv(OUT / "results.csv", index=False, float_format="%.5g")
    allc.drop(columns=["sd"]).to_csv(OUT / "all_candidates_oos.csv.gz", index=False, float_format="%.4g")
    import report
    report.write(df, allc, base, d, pls, bnd, OUT)


if __name__ == "__main__":
    {"gate": gate, "oos": oos}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
