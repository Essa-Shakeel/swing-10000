# Swing 10000 - Strategy Spec

A pre-registered search for long-only swing rules (holds of 1 to 20 days) with a trade win rate of at least 75%. The grid below generates **851,220 candidates** = ENTRY block x FILTER x EXIT x TICKER. A candidate is KEPT only if it passes the gate on the in-sample period (IS, 2003-01-01 to 2014-12-31). Every kept rule is then published with its out-of-sample result (OOS, 2015-01-01 to 2026-11-30), whether it held up or not. Up to 10,000 kept rules are published. If fewer pass, the real number is published. Nothing is padded, and nothing in this file may be changed after the first backtest run.

What a 75% win rate does and does not mean: a rule with a 75% win rate makes money only if `average win / average loss > 1/3`. A small target with a wide stop (or no stop) reaches 75% on almost any rising asset with no signal at all. This spec therefore reports expectancy, profit factor, drawdown and a no-signal baseline next to every win rate, and flags the exit configs that manufacture win rate.

Candidate id = `<entry><variant>-<filter>-<exit>-<TICKER>`, e.g. `E01b-F01-X02-SPY`. Variant letters follow the order of the "values" column (a = first listed). Published rules also get a rank id `SW-00001` ... in the order of the ranking rule.

## Conventions (apply to every row unless the row says otherwise)

- **Data.** Yahoo daily OHLCV, split- and dividend-adjusted (`auto_adjust=True`), 1993-01-29 to 2026-11-30, plus `^VIX` close. The download is saved once and its SHA-256 is published, because Yahoo re-adjusts history on every download.
- **Ticker groups.** CORE4 = SPY QQQ IWM DIA. SECT9 = XLK XLF XLE XLV XLY XLP XLI XLB XLU. EQ16 = CORE4 + EFA EEM + SECT9 + VNQ. RISK17 = EQ16 + HYG (credit trades like equity). REL15 = EQ16 without SPY. DEF6 = TLT IEF LQD TIP GLD DBC. ALL23 = RISK17 + DEF6. **SHY is never traded**: its round-trip cost (5 bp) is about one day of its volatility, so any pass would be an artifact. It stays in the data set only.
- **Notation.** `O H L C V` = open, high, low, close, volume of the traded ticker T on day t. `cc_t = C_t / C_{t-1} - 1`. `ret(n) = C_t / C_{t-n} - 1`. A subscript names another series: `ret_SPY(3)`, `C_LQD`, `VIX_t`.
- **"Data through close t".** A signal on day t may use every bar of every series up to and including day t (O, H, L, C, V of day t included). It may use nothing from day t+1. The order is filled at the open of day t+1. The engine hands the signal function frames truncated at t, so a leak fails loudly. `^VIX` settles at 16:15 ET, 15 minutes after the ETF close; this is safe only because entry is the next open.
- **Indicators.** `SMA(n)`, `EMA(n)` (span n), `std(n)` (rolling, pandas default ddof = 1) on close. `RSI(n)` = Wilder (ewm alpha = 1/n) on close changes. `TR` = true range (uses previous close). `ATR(n)` = Wilder mean of TR. `ATR%(n) = ATR(n) / C`. `ADX(14)`, `+DI(14)`, `-DI(14)` = Wilder. Bollinger lower band `BBL(n,k) = SMA(n) - k x std(n)`; `%b(n,k) = (C - BBL) / (2 x k x std(n))`. `IBS = (C - L) / (H - L)`, 0.5 if H == L. `HH(n)` / `LL(n)` = highest high / lowest low of the last n days **including today**; `maxC(n)` / `minC(n)` the same on closes. `Stoch(n) = 100 x (C - LL(n)) / (HH(n) - LL(n))`, 50 if the range is 0. `streak` = signed count of consecutive up (+) or down (-) closes, 0 on an unchanged close. `ConnorsRSI = [RSI(3) + RSI(2) of streak + PercentRank(cc_t, 100)] / 3`, where PercentRank = percent of the prior 100 values of cc below today's.
- **Inside day** = `H_t < H_{t-1}` and `L_t > L_{t-1}`. **NRn** = today's `H - L` is the smallest of the last n days including today. **Gap** = `(O_t - C_{t-1}) / ATR(14)_{t-1}`.
- **Eligibility and warmup.** A ticker can signal on day t only if it has at least 252 prior bars and every input of the entry block, filter and exit is non-NaN. Tickers that listed late (EEM 2003, GLD 2004, VNQ 2004, DBC 2006, HYG 2007) simply have a shorter IS window; the minimum trade count still applies and `is_start` is published per rule.
- **Trade mechanics.** Signal at close t, buy at `O_{t+1}`. One position per rule; a signal while the rule is in a trade is ignored. A signal on the day the trade exits is valid (the rule is flat after that close). Exits are checked on closes only, starting at the close of the entry day (day 1), and fill at that close. The first true condition ends the trade; if several are true at the same close the fill is the same and the reason is logged in the order stop, target, signal, time. Time stop T = exit at the close of day T if still open.
- **Targets and stops** are given in ATR units and converted to the engine's fixed percent at signal time: `tp% = a x ATR%(14)_t`, target hit when `C >= entry x (1 + tp%)`; `sl% = b x ATR%(14)_t`, stop hit when `C <= entry x (1 - sl%)`. ATR units are used so one exit grid fits SPY, TLT and GLD alike. `engine.exit_table` takes these as per-signal-day arrays of shape (n, 1) in place of a scalar; no engine change is needed. The stop is a closing stop: the realised loss can be larger than `sl%`.
- **Costs (per side, bp of notional).** Tier A (CORE4): 1.0 at the open, 0.5 at the close. Tier B (SECT9, EFA EEM TLT IEF LQD HYG GLD VNQ): 2.0 / 1.0. Tier C (TIP DBC): 3.0 / 2.0. `net = exit / entry - 1 - c_open - c_close` (additive, as in `engine.py`). A trade wins if `net > 0`.
- **Sizing.** 100% of the rule's capital per trade, no leverage, no shorts, idle capital earns 0. The rule's daily return series is marked to market on closes (entry day = open to close) and is 0 when flat.
- **Sample assignment.** A trade belongs to the sample of its entry date. Position state is not reset at 2015-01-01. PRE = 1993 to 2002 is reported for tickers that have it, for information only; it is never used in the gate or the ranking.

## ENTRY blocks

43 blocks, 137 parameter variants. A signal is true at close t when the whole rule is true. "new combination" = assembled for this project from known parts; no claim that nobody has traded it.

| id | name | rule (true at close t) | values | tickers | source |
|---|---|---|---|---|---|
| E01 | rsi2_low | `RSI(2) < a` | a = 5, 10, 15, 25 | ALL23 | Connors & Alvarez 2009, "Short Term Trading Strategies That Work" |
| E02 | rsi34_low | `RSI(n) < a` | (n,a) = (3,10), (3,20), (4,20), (4,30) | ALL23 | Connors & Alvarez 2009, "High Probability ETF Trading" (RSI 3/4 variants) |
| E03 | cum_rsi2 | Sum of `RSI(2)` over the last d days `< a` | (d,a) = (2,35), (2,50), (3,45), (3,60) | ALL23 | Connors & Alvarez 2009, Cumulative RSI |
| E04 | rsi14_low | `RSI(14) < a` | a = 30, 35, 40 | ALL23 | Wilder 1978, "New Concepts in Technical Trading Systems" |
| E05 | stoch_low | `Stoch(n) < a` | (n,a) = (5,10), (5,20), (14,10), (14,20) | ALL23 | Lane stochastic oscillator (classic) |
| E06 | connors_rsi | `ConnorsRSI < a` | a = 10, 15, 20 | ALL23 | Connors, Alvarez & Radtke 2012, "An Introduction to ConnorsRSI" |
| E07 | nday_close_low | `C_t = minC(n)` | n = 5, 7, 10 | ALL23 | Connors & Alvarez 2009, Double 7's (entry leg) |
| E08 | ibs_low | `IBS < a` | a = 0.1, 0.2, 0.3 | ALL23 | Pagonidis 2013, "The IBS Effect: Mean Reversion in Equity ETFs" (NAAIM) |
| E09 | ibs_avg_low | Mean of IBS over the last d days `< a` | (d,a) = (2,0.2), (2,0.3), (3,0.3) | ALL23 | IBS practitioner variant |
| E10 | ibs_rsi2 | `IBS < 0.2` and `RSI(2) < a` | a = 10, 20, 30 | ALL23 | Practitioner combination of E01 and E08 |
| E11 | nday_low_touch | `L_t = LL(n)` | n = 5, 10, 20 | ALL23 | Donchian channel fade (classic) |
| E12 | failed_breakdown | `L_t < min(L over t-n..t-1)` and `C_t >` that prior low | n = 10, 20 | ALL23 | Raschke & Connors 1995, "Street Smarts", Turtle Soup, adapted to close confirmation |
| E13 | down_streak | `streak <= -k` | k = 2, 3, 4, 5 | ALL23 | Connors & Alvarez 2009 (consecutive down days) |
| E14 | lower_lows_highs | Last k days each have a lower high and a lower low than the day before | k = 2, 3, 4 | ALL23 | Connors & Alvarez 2009 (multiple-days-down family) |
| E15 | k_of_m_down | At least k down closes in the last m days | (k,m) = (4,5), (5,6), (6,8) | ALL23 | Connors & Alvarez 2009, "High Probability ETF Trading", MDD |
| E16 | nday_drop_atr | `ret(n) / ATR%(14)_t < -k` | (n,k) = (2,1.5), (3,2.0), (5,2.5), (5,3.5) | ALL23 | Lehmann 1990 (QJE); Jegadeesh 1990 (JF): short-term reversal, here in volatility units |
| E17 | big_down_day | `cc_t < -k x ATR%(14)_{t-1}` | k = 1.0, 1.5, 2.0 | ALL23 | Classic practitioner rule |
| E18 | bb_lower | `C < BBL(n,k)` | (n,k) = (20,2.0), (20,1.5), (10,2.0), (10,1.5) | ALL23 | Bollinger 2001, "Bollinger on Bollinger Bands" |
| E19 | pctb_streak | `%b(5,1) < a` on each of the last d days | (d,a) = (2,0.2), (3,0.2), (2,0.0) | ALL23 | Connors & Alvarez 2009, "High Probability ETF Trading", %b strategy |
| E20 | below_sma_atr | `(SMA(n) - C) / ATR(14) > k` | (n,k) = (5,1.0), (5,1.5), (10,1.5), (10,2.5) | ALL23 | Practitioner (distance from mean in ATR) |
| E21 | keltner_lower | `C < EMA(20) - k x ATR(10)` | k = 1.5, 2.0, 2.5 | ALL23 | Keltner 1960 channel, modern ATR form |
| E22 | days_below_sma5 | `C < SMA(5)` on each of the last k days | k = 3, 4, 5 | ALL23 | Practitioner (mirror of the Connors SMA(5) exit) |
| E23 | pullback_from_high | `maxC(63)` was set on one of days t-10..t-1 and `(maxC(63) - C_t) / ATR(14)_t >= k` | k = 1.5, 2.5, 3.5 | RISK17 | Practitioner "first pullback after a new high" |
| E24 | adx_pullback | `ADX(14) > a`, `+DI > -DI`, `L_t <= EMA(20)_t`, `C_{t-1} > EMA(20)_{t-1}` | a = 25, 30 | RISK17 | Raschke & Connors 1995, Holy Grail, adapted to next-open entry |
| E25 | vix_stretch | `VIX_t > (1 + x) x SMA(VIX,10)_t` | x = 0.05, 0.10, 0.15, 0.20 | RISK17 | Connors & Alvarez 2009, VIX Stretches |
| E26 | vix_rsi2 | `RSI(2) of VIX > a` | a = 85, 90, 95 | RISK17 | Connors & Alvarez 2009, VIX RSI |
| E27 | vix_up_streak | VIX close up k days in a row and `C_t < C_{t-1}` | k = 2, 3, 4 | RISK17 | Practitioner (Connors VIX family) |
| E28 | vix_nday_high | `VIX_t` = highest VIX close of the last n days and `C_t < C_{t-1}` | n = 10, 20, 50 | RISK17 | Practitioner (Connors VIX reversal family) |
| E29 | vol_spike_decline | `ATR(3) / ATR(20) > k` and `C_t < C_{t-3}` | k = 1.3, 1.6, 2.0 | ALL23 | new combination |
| E30 | capitulation_bar | `TR_t > k x ATR(14)_{t-1}`, `C_t < C_{t-1}`, `IBS < 0.25` | k = 1.5, 2.0, 2.5 | ALL23 | Practitioner (wide-range bar closing on its low) |
| E31 | gap_down_weak_close | `Gap < -k` and `C_t <= O_t` | k = 0.5, 1.0, 1.5 | ALL23 | Practitioner (unfilled gap down) |
| E32 | exhaustion_gap | `C_{t-1} < C_{t-2} < C_{t-3}` and `Gap < -k` | k = 0.3, 0.6, 1.0 | RISK17 | new combination |
| E33 | nr_after_decline | NRn and `C_t < SMA(5)` and `C_t < C_{t-3}` | n = 4, 7 | ALL23 | new combination (Crabel 1990 NR4/NR7 used as a pause after a decline) |
| E34 | inside_day_oversold | Inside day, `C_{t-1} < C_{t-2}`, `RSI(2) < a` | a = 20, 35, 50 | ALL23 | new combination (Crabel 1990 inside day + Connors RSI(2)) |
| E35 | weak_vs_spy | `ret(n) - ret_SPY(n) < -k x ATR%(14)_t` | (n,k) = (3,1.0), (5,1.5), (5,2.5), (10,2.5) | REL15 | Relative-value reversal in the spirit of Gatev, Goetzmann & Rouwenhorst 2006 (RFS) |
| E36 | sector_laggard | T is among the k worst of the eligible SECT9 by `ret(n)` | (n,k) = (3,1), (5,1), (5,2), (10,1) | SECT9 | Lehmann 1990 cross-sectional reversal, applied to sectors |
| E37 | dip_in_up_market | `ret_SPY(3) > 0` and `RSI(2) < a` | a = 5, 10, 20 | REL15 | new combination (dip not explained by the market) |
| E38 | dip_with_bond_bid | `RSI(2) < a` and `ret_TLT(3) > 0` | a = 10, 20, 30 | EQ16 | new combination (flight-to-quality dip) |
| E39 | dip_credit_holds | `ret(3) / ATR%(14)_t < -k` and `C_LQD > SMA(20) of LQD` | k = 1.0, 1.5, 2.0 | EQ16 | new combination (equity sell-off that credit does not confirm) |
| E40 | volume_climax | `V_t > k x SMA(V,20)_{t-1}`, `C_t < C_{t-1}`, `IBS < 0.5` | k = 1.5, 2.0, 2.5 | ALL23 | Campbell, Grossman & Wang 1993 (QJE): high-volume declines reverse more |
| E41 | month_end_dip | t is one of the last 3 trading days of the month and `RSI(2) < a` | a = 15, 30, 50 | EQ16 | new combination (turn of the month, Ariel 1987 / Lakonishok & Smidt 1988, + dip) |
| E42 | repeat_oversold | `RSI(2)_t < a` and at least k of days t-4..t have `RSI(2) < a` | (a,k) = (10,2), (10,3), (20,3) | ALL23 | new combination |
| E43 | triple_confirm | `C < BBL(20,k)`, `IBS < 0.3`, `C_t < C_{t-1} < C_{t-2}` | k = 1.0, 1.5, 2.0 | ALL23 | new combination |

## FILTERS

A filter is evaluated at close t together with the entry signal. Both must be true.

| id | name | rule | note |
|---|---|---|---|
| F00 | none | always true | |
| F01 | own_uptrend | `C > SMA(200)` | Faber 2007; Connors' standard filter |
| F02 | golden_state | `SMA(50) > SMA(200)` | |
| F03 | market_uptrend | `C_SPY > SMA(200) of SPY` | Skipped for ticker SPY (identical to F01) |
| F04 | vix_calm | `VIX < 20` | |
| F05 | vix_elevated | `VIX >= 20` | Nagel 2012 (RFS): reversal pays more when VIX is high |
| F06 | high_vol | `ATR%(14)` above its own 252-day median | |
| F07 | low_vol | `ATR%(14)` at or below its own 252-day median | |
| F08 | mom6_positive | `ret(126) > 0` | |
| F09 | own_downtrend | `C < SMA(200)` | control: dip buying below the 200-day is the known weak side |

Day-of-week filters are left out on purpose: they multiply the grid by five with no economic reason.

## EXIT configs

Signal exits: **S5** = `C > SMA(5)`. **R70** = `RSI(2) > 70`. **PH** = `C > H` of the previous day. **UP1** = `C > C` of the previous day. TP and SL are in ATR units (see Conventions). T = time stop in days, mandatory.

Flags, set by rule and not by judgment: **M** (manufactured win rate) = has a target and either no stop or `SL >= 2 x TP`. **NS** = no price stop (only signal and time exits limit the loss). **C** = control, expected to fail the gate.

| id | signal | TP | SL | T | flag |
|---|---|---|---|---|---|
| X01 | S5 | - | - | 10 | NS |
| X02 | S5 | - | 3.0 | 10 | |
| X03 | S5 | - | 1.5 | 10 | |
| X04 | R70 | - | - | 10 | NS |
| X05 | R70 | - | 3.0 | 10 | |
| X06 | PH | - | - | 5 | NS |
| X07 | PH | - | 3.0 | 5 | |
| X08 | PH | - | - | 10 | NS |
| X09 | UP1 | - | - | 5 | NS |
| X10 | UP1 | - | 2.0 | 5 | |
| X11 | - | - | - | 3 | NS |
| X12 | - | - | - | 5 | NS |
| X13 | - | - | - | 10 | NS |
| X14 | - | - | 2.0 | 5 | |
| X15 | - | 1.0 | 1.0 | 5 | |
| X16 | - | 1.0 | 1.0 | 10 | |
| X17 | - | 1.5 | 1.5 | 10 | |
| X18 | - | 2.0 | 2.0 | 20 | |
| X19 | - | 2.0 | 1.0 | 10 | C |
| X20 | - | 1.0 | 1.5 | 10 | |
| X21 | S5 | 1.5 | 2.0 | 10 | |
| X22 | PH | 1.0 | 1.5 | 5 | |
| X23 | R70 | 2.0 | 2.5 | 10 | |
| X24 | - | 0.5 | 1.0 | 5 | M |
| X25 | - | 0.5 | 2.0 | 10 | M |
| X26 | - | 0.5 | 3.0 | 20 | M |
| X27 | - | 0.5 | - | 20 | M, NS |
| X28 | - | 1.0 | 3.0 | 20 | M |
| X29 | - | 1.0 | - | 20 | M, NS |
| X30 | - | 0.25 | 4.0 | 20 | M, C |

30 exits, 7 flagged M. The M exits stay in the grid so the results can show what they do: a high win rate with a poor payoff ratio and deep drawdowns. They are never hidden and never counted without the flag.

## TICKERS per block family

| family | blocks | universe | why |
|---|---|---|---|
| Own-price mean reversion (oscillators, range, streaks, bands, gaps, volume) | E01-E22, E29-E31, E33, E34, E40, E42, E43 | ALL23 | The evidence is for equity ETFs. DEF6 (bonds, gold, commodities) is included as a test, not a promise: expect far fewer passes there. |
| Trend pullback, exhaustion gap | E23, E24, E32 | RISK17 | Need an upward drift to pull back from. |
| VIX | E25-E28 | RISK17 | VIX is S&P 500 option volatility; it says nothing direct about TLT or GLD. |
| Relative to SPY | E35, E37 | REL15 | Undefined for SPY itself. |
| Sector rank | E36 | SECT9 | Ranking needs a like-for-like peer set. |
| Cross-asset and calendar | E38, E39, E41 | EQ16 | Built on equity-specific effects. |

## Candidate count

| universe | size | blocks | variants | variant x ticker pairs |
|---|---|---|---|---|
| ALL23 | 23 | 30 | 96 | 2,208 |
| RISK17 | 17 | 7 | 21 | 357 |
| EQ16 | 16 | 3 | 9 | 144 |
| REL15 | 15 | 2 | 7 | 105 |
| SECT9 | 9 | 1 | 4 | 36 |
| total | | 43 | 137 | 2,850 |

`2,850 pairs x 10 filters x 30 exits = 855,000`. F03 is skipped on SPY: `126 SPY pairs x 30 exits = 3,780` removed. **Total = 851,220 candidates.** The engine must assert this number before it runs. N for every multiple-testing correction is 851,220, including candidates that never trade.

Expected pass rate, stated before any run and therefore a guess: 2% to 6% of candidates pass the raw gate (roughly 17,000 to 50,000), most of them on RISK17 and a large share on M-flagged exits. After duplicate removal I expect 8,000 to 25,000 distinct passers, of which perhaps 5,000 to 15,000 are not M-flagged. So 10,000 is plausible but not assured. If the real number is 3,000, the repo publishes 3,000.

Expected out-of-sample result, also a guess: the gate selects on a noisy number, so OOS win rates will fall, typically by 5 to 10 points. Short-term mean reversion in US equity ETFs has also weakened since about 2013. I expect well under half of the kept rules to stay at or above 75% OOS. That fraction is the headline number of the project, whatever it turns out to be.

## Gate and publication rule

**In-sample gate.** A candidate is KEPT only if all of these hold on IS trades at 1x cost:
1. IS trades >= 50.
2. IS win rate >= 75.0% (net of costs).
3. IS expectancy (mean net return per trade) > 0.

Nothing else gates, and no OOS or PRE number is read before the kept list is frozen. The frozen list (ids only) is committed to git before the OOS columns are computed.

**Duplicates.**
- Exact: candidates on the same ticker with identical IS trade lists (same entry and exit dates) count once. Keep the one with the fewest active components (filter none before a filter, fewer exit legs first), then the lowest id. The dropped ids are listed as aliases.
- Near: same ticker, same exit id, and Jaccard overlap of IS entry dates >= 0.90. Keep the better-ranked rule.
- Every kept rule gets an `entry_cluster` id (same ticker, entry-date Jaccard >= 0.90, any exit). The README reports the number of clusters next to the number of rules, because 10,000 rules are far fewer than 10,000 independent ideas.

**Ranking (IS only).** Rank kept rules by the IS trade t-statistic, `t_IS = mean(net) / std(net) x sqrt(n)`, highest first. This rewards a steady payoff and penalises the large rare losses of wide-stop exits. Ties: more IS trades, then lowest id.

**Published set.** If more than 10,000 rules survive, walk down the ranking and take a rule unless it breaks a cap: at most 30 rules per (entry block, ticker) and at most 2,000 M-flagged rules in total. Stop at 10,000. If 10,000 or fewer survive, publish all of them and ignore the caps. The README always states: candidates tested, raw passers, passers after duplicates, published, entry clusters, and the M-flagged share.

**Per-rule columns** (IS and OOS side by side, PRE where it exists): trades, win rate, Wilson 95% interval on the win rate, expectancy, median trade, average win, average loss, payoff ratio, profit factor, worst trade, worst intratrade low versus entry (from daily lows), max drawdown of the rule's daily equity curve, average hold in days, percent of days in the market, annualised Sharpe of the daily return series, exit flags.

**Baseline.** For every (exit, ticker, sample), `base_wr` and `base_exp` = the result of buying at every eligible open with that exit and no signal (independent, overlapping trades, same costs). Each rule reports `wr_edge = win rate - base_wr` and `exp_edge = expectancy - base_exp`. A 78% win rate on an exit whose baseline is 76% is not a signal.

**OOS status**, one label per rule:
- `held`: OOS win rate >= 75% and OOS expectancy > 0.
- `within_noise`: OOS win rate < 75% but the Wilson upper bound >= 75%, and OOS expectancy > 0.
- `faded`: Wilson upper bound < 75% but OOS expectancy > 0.
- `failed`: OOS expectancy <= 0.
- `too_few`: fewer than 20 OOS trades. Still published.

The Wilson interval treats trades as independent. They are not (trades cluster in sell-offs), so the true interval is wider.

**2x-cost check.** Re-run every kept rule with all costs doubled. Report IS and OOS win rate and expectancy at 2x. Flag `cost_fragile` if OOS expectancy at 2x is <= 0. This does not change the kept list.

**Deflated Sharpe Ratio.** Bailey & Lopez de Prado 2014, on the OOS daily Sharpe of each kept rule, with skew and kurtosis of its daily returns, `N = 851,220`, and V = the variance of OOS Sharpe across all candidates that have at least 2 OOS trades. Also reported on IS. Candidates are highly correlated, so N = all is conservative; that is the intended direction. The bar is DSR >= 0.95. Expect very few rules to clear it, possibly none.

**Aggregate tables (the README headline, in this order).** Count of kept rules by OOS status. Median IS and median OOS win rate. Share with OOS profit factor > 1. The same split by M flag, by ticker group and by entry block. The control comparison: the share of NOT-kept candidates with OOS win rate >= 75%, next to the share for kept rules; if the two are close, the gate carried no information. No individual rule is shown as "best" on its OOS result; any rule named in the README is named by its IS rank and shown with its DSR.

## Traps

- **Win rate is not edge.** Break-even payoff at 75% wins is 1/3. Always read win rate with expectancy, profit factor, max drawdown and `wr_edge`. M-flagged exits will top the win-rate table and sit near the bottom on payoff.
- **Selection bias is built in.** Picking the >= 75% rows out of 851,220 guarantees thousands of lucky ones. With 50 trades and a true win rate of 65%, about 7% of candidates still show 75% or more. The OOS columns are the result; the IS columns are the filter.
- **Same-bar lookahead.** A signal uses close t and fills at open t+1, never at close t. Truncate the frames; test that changing bar t+1 never changes the signal at t.
- **Close-fill exits are slightly generous.** Signal, target and stop exits are decided on a close and filled at that same close (a market-on-close order placed seconds before the print). Stops are closing stops, so intraday damage is hidden: report the intratrade low.
- **Adjusted prices.** Ratios within a bar (IBS, gaps in ATR units) are safe. Thresholds are never dollar levels. Yahoo re-adjusts history, so freeze and hash the download or the kept list will not reproduce.
- **Late listings.** GLD, VNQ, DBC, HYG and EEM have short IS windows. HYG's IS is mostly 2008-2014. Never backfill and never borrow another ticker's history.
- **Overlap.** The same sell-off triggers thousands of rules on the same days. Count clusters, not rules, and never add rule returns together as if they were independent bets.
- **Do not touch the grid after the first run.** Any new block, value, filter or exit added after seeing results raises N and must be declared as a new version with the old results kept.
