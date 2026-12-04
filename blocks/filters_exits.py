"""The 10 filters (F00-F09) and 30 exit configurations (X01-X30) from SPEC.md."""
from blocks.lib import atr_pct, col, rsi, ret, sma

FILTERS = {
    "F00": ("none", lambda d: d.close.notna()),
    "F01": ("own_uptrend", lambda d: d.close > sma(d.close, 200)),
    "F02": ("golden_state", lambda d: sma(d.close, 50) > sma(d.close, 200)),
    "F03": ("market_uptrend", lambda d: col(d.close["SPY"] > sma(d.close["SPY"], 200), None, d.close)),
    "F04": ("vix_calm", lambda d: col(d.vix < 20, None, d.close)),
    "F05": ("vix_elevated", lambda d: col(d.vix >= 20, None, d.close)),
    "F06": ("high_vol", lambda d: atr_pct(d) > atr_pct(d).rolling(252).median()),
    "F07": ("low_vol", lambda d: atr_pct(d) <= atr_pct(d).rolling(252).median()),
    "F08": ("mom6_positive", lambda d: ret(d.close, 126) > 0),
    "F09": ("own_downtrend", lambda d: d.close < sma(d.close, 200)),
}

SIGNAL_EXITS = {
    "S5": lambda d: d.close > sma(d.close, 5),
    "R70": lambda d: rsi(d.close, 2) > 70,
    "PH": lambda d: d.close > d.high.shift(1),
    "UP1": lambda d: d.close > d.close.shift(1),
}

# id: (signal exit, take profit in ATR units, stop loss in ATR units, max hold days, flags)
EXITS = {
    "X01": ("S5", None, None, 10, "NS"), "X02": ("S5", None, 3.0, 10, ""), "X03": ("S5", None, 1.5, 10, ""),
    "X04": ("R70", None, None, 10, "NS"), "X05": ("R70", None, 3.0, 10, ""), "X06": ("PH", None, None, 5, "NS"),
    "X07": ("PH", None, 3.0, 5, ""), "X08": ("PH", None, None, 10, "NS"), "X09": ("UP1", None, None, 5, "NS"),
    "X10": ("UP1", None, 2.0, 5, ""), "X11": (None, None, None, 3, "NS"), "X12": (None, None, None, 5, "NS"),
    "X13": (None, None, None, 10, "NS"), "X14": (None, None, 2.0, 5, ""), "X15": (None, 1.0, 1.0, 5, ""),
    "X16": (None, 1.0, 1.0, 10, ""), "X17": (None, 1.5, 1.5, 10, ""), "X18": (None, 2.0, 2.0, 20, ""),
    "X19": (None, 2.0, 1.0, 10, "C"), "X20": (None, 1.0, 1.5, 10, ""), "X21": ("S5", 1.5, 2.0, 10, ""),
    "X22": ("PH", 1.0, 1.5, 5, ""), "X23": ("R70", 2.0, 2.5, 10, ""), "X24": (None, 0.5, 1.0, 5, "M"),
    "X25": (None, 0.5, 2.0, 10, "M"), "X26": (None, 0.5, 3.0, 20, "M"), "X27": (None, 0.5, None, 20, "M,NS"),
    "X28": (None, 1.0, 3.0, 20, "M"), "X29": (None, 1.0, None, 20, "M,NS"), "X30": (None, 0.25, 4.0, 20, "M,C"),
}


def _flags_ok():
    """The M flag is set by rule: a target and either no stop or a stop at least twice the target."""
    for k, (_, tp, sl, _, f) in EXITS.items():
        m = tp is not None and (sl is None or sl >= 2 * tp)
        assert m == ("M" in f), k


_flags_ok()


def exit_arrays(d, ticker, exit_id, atrp=None):
    """Per-signal-day target and stop (as fractions, shape (n, 1)) plus the signal-exit array for one ticker."""
    sig, tp, sl, hold, _ = EXITS[exit_id]
    a = (atrp if atrp is not None else atr_pct(d)[ticker]).values[:, None]
    s = SIGNAL_EXITS[sig](d)[ticker].fillna(False).values.astype(bool) if sig else None
    return (tp * a if tp is not None else None), (sl * a if sl is not None else None), hold, s
