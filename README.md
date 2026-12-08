# Swing 10000

10,000 swing-trading rules that each won at least 75% of their trades from 2003 to 2014, and an honest record of what they did from 2015 to 2026.

The rules are built from 43 entry signals (short-term mean reversion: RSI, IBS, stochastics, Bollinger and Keltner bands, down streaks, VIX spikes, gaps, relative weakness, cross-asset confirmations and 9 new combinations), 10 filters and 30 exits, applied to 23 ETFs. That grid makes 851,220 candidate rules. The 10,000 published here were picked using **only** 2003-2014 data. The list was committed to git (commit `3d00faf`) before a single 2015-2026 number was computed.

**The short answer:** a 75% win rate is easy to find in the past and hard to keep. About one rule in five kept it, stayed profitable and did better than simply buying on random days. None of them is statistically proven once you account for the 851,220 rules that were tried.

![Win rate before and after 2015](results/win_rate_before_after.png)

## Results at a glance

| | |
|---|---|
| Candidate rules tested | 851,220 |
| Won 75%+ of trades and made money in 2003-2014 (with 50+ trades) | 92,516 |
| ... after removing duplicates | 86,925 |
| Published (top 10,000 by in-sample t-statistic, capped per signal and ticker) | 10,000 |
| Independent entry patterns among them | 5,910 |
| Still at 75%+ and profitable in 2015-2026 | 3,179 (32%) |
| **... with a normal exit, and better than a random entry on both win rate and profit** | **1,717 of 8,000 (21%)** |
| Profitable in 2015-2026 (profit factor above 1) | 83% |
| Lose money if trading costs double | 1,998 |
| Statistically significant after 851,220 trials (Deflated Sharpe 0.95 or more) | 0 (best: 0.33) |

What happened to all 10,000 after 2015:

| Status | Rules | Meaning |
|---|---|---|
| Held | 3,179 | 75%+ win rate and profitable |
| Within noise | 4,147 | below 75%, but the 95% interval still reaches 75%, and profitable |
| Faded | 1,018 | clearly below 75%, still profitable |
| Failed | 1,656 | lost money |

## Why win rate alone is misleading

Two things inflate a win rate without any skill.

**1. The exit.** 2,000 of the 10,000 rules use a small profit target with a wide stop or no stop. That shape wins most trades by design and loses big on the rest. These rules "held" 75% far more often (1,397 of 2,000), but their average win is only 0.29 times their average loss, and only 537 of them beat a random entry. They are kept and flagged, not hidden, so you can see the effect.

![Win rate vs payoff](results/win_rate_vs_payoff.png)

**2. A rising market.** Buying ETFs on random days with the same exits already wins about 68% of the time in 2015-2026, because the market mostly went up. Every rule is therefore compared with its own no-signal baseline (same ticker, same exit, every day). For the normal-exit rules, the signals add a median of 2.8 points of win rate and 9 bp of profit per trade over that baseline. 31% of them actually won less often than a random entry after 2015.

**Did the selection carry any information?** Yes. Among normal-exit rules, 22% of the ones selected on 2003-2014 stayed at 75%+ after 2015, against 7% of the ones that were not selected. The past win rate predicted the future one about three times better than chance. It just predicted it much less well than the 75%+ in-sample numbers suggest.

## The 1,717 that held up

Normal exits, 75%+ win rate and profitable after 2015, and better than a random entry on both counts. They fall into 1,067 independent entry patterns, and none of them loses money at double costs. Their medians after 2015:

| Win rate | Profit per trade | Profit factor | Worst drawdown | Days held | Time in the market | Trades |
|---|---|---|---|---|---|---|
| 77.5% | 51 bp | 2.0 | -12.5% | 3.6 | 9% | 77 |

They are flagged `beat_baseline = True` in [results/results.csv](results/results.csv).

## Three examples

These are the three highest-ranked rules (in-sample t-statistic) with normal exits and different entry signals. They were chosen by the 2003-2014 ranking, not by how they did afterwards, so one of them failed.

**E22v1-F07-X04-QQQ.** Buy QQQ at the next open after it has closed below its 5-day average three days in a row, only when its volatility is at or below its one-year median. Sell when the 2-day RSI closes above 70, or after 10 days. 2003-2014: 79% win rate. 2015-2026: 78% (90 trades), 47 bp per trade, profit factor 2.4. Caveat: its 95% interval runs from 68% to 85%, and a random entry with the same exit won 70.5%.

**E15v2-F04-X08-XLK.** Buy XLK (technology) after at least 5 down closes in 6 days, only when the VIX is below 20. Sell when the close beats the previous day's high, or after 10 days. 2003-2014: 86%. 2015-2026: 83%, 73 bp per trade. Caveat: only 48 trades after 2015, and it is in the market just 4% of the time.

**E39v1-F07-X04-XLU.** Buy XLU (utilities) after a 3-day drop of more than one average true range while corporate bonds (LQD) are above their 20-day average. Sell on RSI(2) above 70, or after 10 days. 2003-2014: 83%. 2015-2026: 66% and a small loss. Rules built on this signal and ticker held the top two in-sample ranks, and every one of them in the top 200 failed afterwards. This is what overfitting looks like.

## Method

- **Data.** Yahoo Finance daily adjusted prices for 24 ETFs and the VIX, 1993-2026. Yahoo re-adjusts history, so the exact file used is identified by its SHA-256: `12bd7ffb03aeafff0f693c5a87def4ce963c4c06949497a492119b911c3559ed`. It is not stored in this repo.
- **Trades.** The signal is read at the close; the trade opens at the next day's open. Exits are checked on closes and filled at that close. One position per rule; a new signal during a trade is ignored. Long only.
- **Costs.** Charged per side by ticker: 1 bp at the open and 0.5 bp at the close for SPY, QQQ, IWM and DIA; 2 bp and 1 bp for the other ETFs; 3 bp and 2 bp for TIP and DBC. SHY is never traded because its costs are about a day of its volatility. A trade wins only if it is positive after costs.
- **Gate (2003-2014 only).** At least 50 trades, a win rate of 75% or more, and positive average profit per trade. Exact duplicates (identical trades) and near duplicates (90%+ of the same entry days with the same exit) are removed. Rules are ranked by the t-statistic of their in-sample trades. Caps keep any single signal-and-ticker pair to 30 rules and the flagged exits to 2,000.
- **No peeking.** Every entry signal is re-run on history cut at three dates (a 2008 crash day, a quiet month-end, a 2020 crash day), and its signals before the cut must not change. All 137 signal variants pass. The selected list was committed before the out-of-sample pass ran.
- **Significance.** The Deflated Sharpe Ratio (Bailey and López de Prado, 2014) uses N = 851,220, the number of rules tried. The spread of Sharpe ratios it needs is estimated from a random 20,000 of the candidates rather than all of them, which moves the threshold by about 1%.

Known limits:
- **Closing stops.** Stops are checked on closes, so intraday losses can be deeper. The `worst_low` column reports the worst intraday dip.
- **Win-rate intervals.** The Wilson intervals assume trades are independent. They are not, because sell-offs trigger many rules at once.
- **Trades open at the end.** Trades still open at the end of the data (0.5% of trades after 2015) are left out.
- **Bonds, gold and commodities.** Rules on these held up far less often (9%) than rules on equity and credit ETFs (34%).

## Files

```
engine.py              exit tables, trade walk, statistics
run.py                 python run.py gate  (2003-2014 selection)  /  python run.py oos  (2015-2026 scoring)
check_block.py         lookahead test for every entry signal
report.py              charts and tables
blocks/                43 entry signals (e01-e43), filters and exits, shared indicators
SPEC.md                the full grid, the gate and the publication rule, written before any test
results/results.csv    the 10,000 rules with every metric, before and after 2015
results/kept_ids.txt   the frozen list
results/all_candidates_*.csv.gz   every one of the 851,220 candidates, in-sample and out-of-sample
```

A rule ID reads as `entry signal and variant - filter - exit - ticker`. For example, `E22v1-F07-X04-QQQ` is entry signal E22 variant 1, filter F07, exit X04, traded on QQQ. Each part is defined in [SPEC.md](SPEC.md).

## Run it yourself

```
pip install -r requirements.txt
python tests/test_engine.py
python check_block.py
python run.py gate
python run.py oos
```

The in-sample pass tests all 851,220 rules, so expect a long run; it uses every CPU core.

Sister projects: [Strategy Finale](https://github.com/Essa-Shakeel/strategy-finale) (one rule picked from all of them and tested on 2024-2026), [Quant 100](https://github.com/Essa-Shakeel/quant-100) and [Day Trade 1000](https://github.com/Essa-Shakeel/daytrade-1000).

## Disclaimer

This is research and education, not investment advice. Backtests are simulations: they are not live trading results and they do not predict future returns. A rule that won 75% of its trades in the past can lose money in the future, as about a sixth of these did.

## License

MIT
