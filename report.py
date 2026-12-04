"""Charts and markdown tables for the results folder."""
import logging

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

import engine as E  # noqa: E402
from blocks.lib import GROUPS  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]  # validated for colour-vision deficiency; also direct-labelled
BENCH = "#9a9993"
plt.rcParams.update({
    "font.family": ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "xtick.major.size": 0, "ytick.major.size": 0,
})
FOOT = ("Daily data 2003 to Nov 2026. Signal at the close, entry at the next open, exits on closes. Net of 1-3 bps "
        "per side. Backtests are not live results and do not predict future returns.")
STATUS = ["held", "within_noise", "faded", "failed", "too_few"]
LABEL = {"held": "Held 75%+", "within_noise": "Below 75%, within noise", "faded": "Below 75%, still profitable",
         "failed": "Lost money", "too_few": "Under 20 trades"}


def _frame(fig, title, sub):
    fig.text(0.08, 0.94, title, fontsize=15, weight="semibold", color=INK)
    fig.text(0.08, 0.895, sub, fontsize=10, color=INK2)
    fig.text(0.08, 0.02, FOOT, fontsize=7.5, color=MUTED, wrap=True)


def wr_chart(df, path):
    fig, ax = plt.subplots(figsize=(10, 6.4))
    s = df[df.OOS_trades >= 20]
    ax.scatter(s.IS_win_rate * 100, s.OOS_win_rate * 100, s=6, color=SERIES[0], alpha=0.25, edgecolor="none")
    ax.axhline(75, color=INK2, lw=0.9, ls=(0, (4, 3)))
    ax.axvline(75, color=AXIS, lw=0.9)
    held = (s.OOS_win_rate >= 0.75).mean()
    ax.annotate(f"{held:.0%} stayed at 75% or more", xy=(0.99, 0.97), xycoords="axes fraction", ha="right",
                va="top", fontsize=10, color=INK, weight="semibold")
    ax.set_xlabel("Win rate 2003-2014 (%), the period used to select")
    ax.set_ylabel("Win rate 2015-2026 (%), never seen when selecting")
    fig.subplots_adjust(left=0.08, right=0.96, top=0.84, bottom=0.14)
    _frame(fig, "Every published rule won 75%+ of trades before 2015. After 2015:",
           "Each dot is one rule with at least 20 trades after 2015. The dashed line is the 75% bar.")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def status_chart(df, path):
    counts = df.oos_status.value_counts().reindex(STATUS).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    y = np.arange(len(STATUS))[::-1]
    ax.barh(y, counts.values, color=SERIES[0], height=0.55)
    for yi, v in zip(y, counts.values):
        ax.annotate(f"{v:,}  ({v / counts.sum():.0%})", (v, yi), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK)
    ax.set_yticks(y, [LABEL[s] for s in STATUS])
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlim(0, counts.max() * 1.25)
    fig.subplots_adjust(left=0.26, right=0.96, top=0.78, bottom=0.16)
    _frame(fig, "What happened to the published rules after 2015", f"{len(df):,} rules, out-of-sample 2015-2026")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def payoff_chart(df, path):
    fig, ax = plt.subplots(figsize=(10, 6.4))
    s = df[(df.OOS_trades >= 20) & np.isfinite(df.OOS_payoff)]
    m = s.exit_flag.fillna("").str.contains("M")
    ax.scatter(s[~m].OOS_win_rate * 100, s[~m].OOS_payoff, s=6, color=SERIES[0], alpha=0.3, edgecolor="none",
               label="Normal exits")
    ax.scatter(s[m].OOS_win_rate * 100, s[m].OOS_payoff, s=6, color=SERIES[1], alpha=0.3, edgecolor="none",
               label="Tight target, wide stop (win rate manufactured)")
    p = np.linspace(40, 99, 200)
    ax.plot(p, (100 - p) / p, color=INK2, lw=1.2, label="Break-even line")
    ax.set_yscale("log")
    ax.set_ylim(0.05, 10)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Win rate 2015-2026 (%)")
    ax.set_ylabel("Average win / average loss (log scale)")
    ax.legend(loc="upper right", frameon=False, fontsize=9, labelcolor=INK2, markerscale=3)
    fig.subplots_adjust(left=0.09, right=0.96, top=0.84, bottom=0.14)
    _frame(fig, "A high win rate only pays if the wins are not tiny",
           "Rules below the line lost money after 2015 even with a high win rate.")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def equity_card(r, pl, d, path, color):
    """Growth of $10,000 for one rule vs buying and holding its ticker, 2003-2026."""
    import run
    xid = r.exit
    ex, net = run.exit_table(pl, r.ticker, xid)
    taken = E.walk(np.flatnonzero(pl["entries"][(r.block, int(r.variant))] & pl["elig"] & pl["filters"][r["filter"]]),
                   ex)
    cin, cout = run.costs(r.ticker)
    rr = E.daily_returns(d.idx, pl["c"], pl["o"], taken, ex, cin, cout)[E.IS_START:]
    hold = d.close[r.ticker][E.IS_START:].pct_change(fill_method=None).fillna(0.0)
    fig, ax = plt.subplots(figsize=(8, 8))
    for x, lab, c, lw in ((hold, f"{r.ticker} buy & hold", BENCH, 1.0), (rr, "Rule", color, 1.5)):
        eq = 10_000 * (1 + x).cumprod()
        ax.plot(eq.index, eq, color=c, lw=lw, label=lab)
        ax.annotate(f"${eq.iloc[-1]:,.0f}", (eq.index[-1], eq.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK, annotation_clip=False)
    ax.axvline(pd.Timestamp(E.OOS_START), color=AXIS, lw=0.9, ls=(0, (4, 3)))
    ax.annotate("selected on data before this line", (pd.Timestamp(E.OOS_START), 0.02), xycoords=("data", "axes fraction"),
                xytext=(-6, 0), textcoords="offset points", ha="right", fontsize=8, color=MUTED)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k"))
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK2)
    fig.subplots_adjust(left=0.11, right=0.86, top=0.82, bottom=0.1)
    fig.text(0.11, 0.94, r.id, fontsize=15, weight="semibold", color=INK)
    fig.text(0.11, 0.9, f"Win rate {r.IS_win_rate:.0%} before 2015, {r.OOS_win_rate:.0%} after  ·  "
             f"{r.OOS_exp_bps:.0f} bp per trade after 2015  ·  {int(r.IS_trades + r.OOS_trades)} trades",
             fontsize=10, color=INK2)
    fig.text(0.11, 0.02, FOOT, fontsize=7.5, color=MUTED, wrap=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def _pct(x):
    return "" if x != x else f"{x:.0%}"


def write(df, allc, base, d, pls, bnd, out):
    wr_chart(df, out / "win_rate_before_after.png")
    status_chart(df, out / "oos_status.png")
    payoff_chart(df, out / "win_rate_vs_payoff.png")
    show = df[~df.exit_flag.fillna("").str.contains("M")].sort_values("rank").drop_duplicates("block").head(3)
    for (_, r), c in zip(show.iterrows(), SERIES):
        equity_card(r, pls[r.ticker], d, out / f"{r.id}.png", c)
    df.attrs["showcase"] = list(show.id)
    # block table for RESULTS.md
    g = df.groupby("block").agg(rules=("id", "size"), is_wr=("IS_win_rate", "median"),
                                oos_wr=("OOS_win_rate", "median"), held=("oos_status", lambda s: (s == "held").mean()),
                                exp=("OOS_exp_bps", "median")).sort_values("rules", ascending=False)
    lines = ["# Results", "",
             f"{len(df):,} published rules. Full table with every column: [results.csv](results.csv). "
             "Statuses: held = 75%+ win rate and profitable after 2015; within_noise = below 75% but the 95% "
             "interval still reaches 75%; faded = clearly below 75% but still profitable; failed = lost money "
             "after 2015; too_few = under 20 trades after 2015.", "",
             "| Entry block | Rules | Median win rate 2003-2014 | Median win rate 2015-2026 | Held 75%+ | "
             "Median profit per trade 2015-2026 |", "|---|---|---|---|---|---|"]
    for b, r in g.iterrows():
        lines.append(f"| {b} | {r.rules:,} | {_pct(r.is_wr)} | {_pct(r.oos_wr)} | {_pct(r.held)} | {r.exp:.1f} bp |")
    (out / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # numbers for the README
    k = allc[allc.trades >= 20]
    summary = {
        "published": len(df), "held": int((df.oos_status == "held").sum()),
        "median_is_wr": df.IS_win_rate.median(), "median_oos_wr": df.OOS_win_rate.median(),
        "share_pf_gt_1": (df.OOS_pf > 1).mean(), "cost_fragile": int(df.cost_fragile.sum()),
        "dsr_ge_95": int((df.OOS_dsr >= 0.95).sum()), "best_dsr": df.OOS_dsr.max(),
        "kept_oos_wr75": (df[df.OOS_trades >= 20].OOS_win_rate >= 0.75).mean(),
        "notkept_oos_wr75": (k[~k.kept].win_rate >= 0.75).mean(),
        "m_share": df.exit_flag.fillna("").str.contains("M").mean(),
    }
    pd.Series(summary).to_csv(out / "oos_summary.csv", header=False)
    print(pd.Series(summary).to_string())
