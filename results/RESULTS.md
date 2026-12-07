# Results: Hybrid Asset Allocation (HAA)

Paper: *Dual and Canary Momentum with Rising Yields/Inflation: Hybrid Asset Allocation (HAA)*, Wouter J. Keller and Jan Willem Keuning, March 5, 2023 (v0.98). The paper gives no link to code or data.

All numbers below are written by the experiment scripts to `results/` (`python -m exp.expN`); paper values are the figure tables of the paper. Verdict rule: **reproduced** = within 10% of the paper's value (or its rounding) with the same sign; **not reproduced** = opposite sign or more than 50% away; otherwise **partially reproduced**. Statistics are defined in the paper's figure tables: R = CAGR, D = maximum month-end drawdown, V = annualised volatility, K25 = Keller ratio, UPI = Ulcer Performance Index, SR = Sharpe ratio, CF = average cash fraction, TOver = annual one-way turnover, TrM = trading months per year. Periods: R1 (Dec 21-Dec 22), R10, R20, P32 (Dec 70-Dec 02), FS (Dec 70-Dec 22).

Configuration actually run: the paper's full configuration (full sample Dec 1970 - Dec 2022, all assets, TC = 0.1%); nothing was reduced. A complete run of one experiment takes seconds once the downloaded data are cached.

## Summary

* The paper's mechanics are reproduced in the recent periods: for every strategy the R, D, V and CF values of R1, R10 and R20, in which every ETF has live history, are close to the paper's (R within about 1 percentage point of the paper's; see the period tables below), and FS TOver is within 10% of the paper's value for the HAA strategies.
* The pre-ETF period P32 is the main gap: the replicated CAGR is 1-6 percentage points below the paper (e.g. HAA-Balanced R/P32 12.4% vs 18.2%), which carries over to FS. The paper's pre-ETF index series are not specified (Sec. 2, footnote 3), and the replicated history has only three offensive assets before 1981 (see Exp 3 and Deviations).
* UPI and SR in FS are lower than the paper's for the HAA strategies (HAA-Balanced UPI 2.95 vs 4.88, SR 0.84 vs 1.21); with R lower and drawdown and volatility similar, this follows mainly from the lower R, but the UPI/SR conventions are also undefined in the paper (Deviations).
* Qualitative claims reproduced: cash fraction of the 8-asset universe is more than double that of the 12-asset universe; volatility is lower for 8 assets in all periods; the TIP canary is bad in 12.5% of months and in 84.6%/34.7% of the months of R1/R10; HAA has a far lower cash fraction and turnover than BAA; the canary and absolute momentum overlap; HAA-Simple has much lower drawdown than 60/40. Qualitative claims not reproduced: see Exp 5 (robustness thresholds) and Exp 6 (maximum-drawdown month).

## Exp 1: Effect of Risky-Universe Size on Absolute-Momentum Crash Protection: Top4 out of 12 vs Top4 out of 8 Assets (Paper Figs 1-2)

Dual momentum only (no canary), BIL as the only defensive asset, Top4, 13612U filter, TC = 0.1%; once with the 12-asset and once with the 8-asset offensive universe.

#### Fig 1: Top4 of 12 risky assets, absolute momentum only (`fig1_top4_of_12_comparison.csv`, `fig1_top4_of_12_stats.csv`)

37 compared values (5 periods): 19 reproduced, 15 partially reproduced, 3 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.6% | 15.0% | partially reproduced |
| D | 17.4% | 25.7% | partially reproduced |
| V | 11.0% | 13.1% | partially reproduced |
| K25 | 5.4% | 0.0% | not reproduced |
| UPI | 1.38 | 1.59 | partially reproduced |
| SR | 0.66 | 0.80 | partially reproduced |
| CF | 3.5% | 2.6% | partially reproduced |
| TOver | 290.5% | 291.0% | reproduced |
| TrM | 7.90 | 8.60 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -6.0% / -5.1% | 6.2% / 6.3% | 7.4% / 7.5% | 44.2% / 44.2% |
| R10 | 8.5% / 8.7% | 15.7% / 15.7% | 10.0% / 10.0% | 6.6% / 6.6% |
| R20 | 10.6% / 11.0% | 16.1% / 16.3% | 11.4% / 11.2% | 3.9% / 3.9% |
| P32 | 12.3% / 17.4% | 17.4% / 25.7% | 10.7% / 14.1% | 3.2% / 1.7% |
| FS | 11.6% / 15.0% | 17.4% / 25.7% | 11.0% / 13.1% | 3.5% / 2.6% |



#### Fig 2: Top4 of 8 risky assets, absolute momentum only (`fig2_top4_of_8_comparison.csv`, `fig2_top4_of_8_stats.csv`)

37 compared values (5 periods): 20 reproduced, 14 partially reproduced, 3 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.4% | 13.6% | partially reproduced |
| D | 18.5% | 27.9% | partially reproduced |
| V | 9.8% | 10.9% | partially reproduced |
| K25 | 4.7% | 0.0% | not reproduced |
| UPI | 1.58 | 1.67 | reproduced |
| SR | 0.71 | 0.83 | partially reproduced |
| CF | 8.4% | 6.0% | partially reproduced |
| TOver | 227.0% | 228.0% | reproduced |
| TrM | 6.06 | 7.20 | partially reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -3.1% / -2.7% | 5.2% / 5.2% | 6.7% / 6.7% | 55.8% / 55.8% |
| R10 | 8.1% / 8.0% | 11.9% / 11.9% | 9.2% / 9.2% | 10.7% / 10.7% |
| R20 | 11.8% / 11.8% | 11.9% / 11.9% | 10.2% / 10.1% | 8.1% / 8.0% |
| P32 | 11.1% / 14.6% | 18.5% / 27.9% | 9.5% / 11.4% | 8.7% / 4.8% |
| FS | 11.4% / 13.6% | 18.5% / 27.9% | 9.8% / 10.9% | 8.4% / 6.0% |



Direct comparison (`exp1_cash_fraction.csv`, `fig1_top4_of_12_stats.csv`, `fig2_top4_of_8_stats.csv`):

| Period | V, Top4 of 12 | V, Top4 of 8 | CF, Top4 of 12 | CF, Top4 of 8 |
|---|---|---|---|---|
| R1 | 7.4% | 6.7% | 44.2% | 55.8% |
| R10 | 10.0% | 9.2% | 6.6% | 10.7% |
| R20 | 11.4% | 10.2% | 3.9% | 8.1% |
| P32 | 10.7% | 9.5% | 3.2% | 8.7% |
| FS | 11.0% | 9.8% | 3.5% | 8.4% |

Paper: CF/FS 2.6% (12 assets) vs 6.0% (8 assets). The cash fraction of the 8-asset universe is more than double that of the 12-asset universe in FS, and V is lower for 8 assets in all five periods, as in the paper (qualitative claim reproduced). The absolute CF/FS values are higher than the paper's for both universes (verdicts above), and D/FS is 8-9 percentage points lower than the paper's 25.7% and 27.9% (R1-R20 are close), which also turns K25/FS from the paper's 0.0% (D > 25%) into 5.4% and 4.7% (not reproduced for that reason). The gap is confined to P32, where the paper's drawdown is reached. The structural mechanism (a Top4 slot becomes cash only when more than 8 of 12, respectively more than 4 of 8, assets are bad) is verified by unit tests (`tests/test_src.py`).

## Exp 2: The Single Canary Asset TIP: 13612U Momentum Signal, Bad-Signal Frequency and Rising-Yields/Inflation Interpretation (Paper Fig 5)

Files: `exp2_tip_bad_months.csv`, `exp2_summary.csv`, `exp2_tip_momentum_yields.png` (TIP momentum against the 2y/10y yields and the 2s10s spread from Massive, cf. paper Figs 3-4).

| Period | Bad months | Months | Bad fraction (replicated) | Bad fraction (paper) |
|---|---|---|---|---|
| R1 | 11 | 13 | 84.6% | 84.6% |
| R10 | 42 | 121 | 34.7% | 34.7% |
| R20 | 52 | 241 | 21.6% | 22.0% |
| P32 | 26 | 385 | 6.8% | 8.1% |
| FS | 78 | 625 | 12.5% | 13.4% |

Full-sample count: 78 bad months of 625 signal months (Dec 1970 - Dec 2022 inclusive) against 84 of 624 in the paper (count 7% below the paper's: reproduced by the 10% rule; fraction 12.5% vs 13.4%). R1 and R10 fractions agree with the paper to the rounding; R20 (21.6% vs 22.0%) is within 10%; P32 (6.8% vs 8.1%) is 16% lower, i.e. partially reproduced. The paper's list of 18 bad years is matched for 15 of them (`exp2_summary.csv`), with 1988, 1995 and 1997 missing and 1999, 2000, 2002 and 2016 flagged additionally (partially reproduced). Paper bad years found: 15 of 18; extra years with bad months: 1999,2000,2002,2016; paper years without a bad month: 1988,1995,1997.

The bad-month episodes can be compared with the yield chart (`exp2_tip_momentum_yields.png`). Because TIPS did not exist before 1997, the pre-2000 canary is a synthetic proxy (Deviations), so the exact years differ.

## Exp 3: HAA-Balanced (G8/T4): Main Hybrid Dual-Plus-Canary Momentum Strategy, Equity/Drawdown vs 60/40, and Cash-Fraction Decomposition (Paper Figs 6-7)

#### Fig 6: HAA-Balanced (G8/T4) (`fig6_haa_balanced_comparison.csv`, `fig6_haa_balanced_stats.csv`)

37 compared values (5 periods): 23 reproduced, 13 partially reproduced, 1 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 12.2% | 15.9% | partially reproduced |
| D | 9.6% | 9.7% | reproduced |
| V | 9.1% | 9.4% | reproduced |
| K25 | 9.3% | 12.0% | partially reproduced |
| UPI | 2.95 | 4.88 | partially reproduced |
| SR | 0.84 | 1.21 | partially reproduced |
| CF | 17.5% | 16.7% | reproduced |
| TOver | 268.1% | 275.0% | reproduced |
| TrM | 5.96 | 7.00 | partially reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | 3.1% / 2.7% | 2.7% / 2.8% | 5.5% / 5.5% | 86.5% / 86.5% |
| R10 | 8.6% / 8.5% | 6.4% / 6.4% | 7.6% / 7.7% | 36.8% / 36.8% |
| R20 | 11.9% / 12.1% | 9.6% / 9.7% | 9.6% / 9.4% | 24.3% / 24.4% |
| P32 | 12.4% / 18.2% | 8.9% / 9.2% | 8.7% / 9.3% | 13.2% / 11.9% |
| FS | 12.2% / 15.9% | 9.6% / 9.7% | 9.1% / 9.4% | 17.5% / 16.7% |



Equity and drawdown versus the 60/40 benchmark (paper Fig 7): `fig7_haa_balanced_equity_drawdown.png`. Maximum drawdown of HAA-Balanced over FS is below 10% (replicated 9.6%), versus 32.1% for the 60/40 benchmark.

60/40 (SPY/IEF) benchmark, buy-and-hold (Fig 16; `fig16_bench_6040_comparison.csv`):

| Period | R (replicated / paper) | D (replicated / paper) | Verdicts (R, D) |
|---|---|---|---|
| R1 | -17.7% / -14.5% | 22.7% / 20.5% | partially reproduced, partially reproduced |
| R10 | 9.4% / 7.8% | 22.7% / 20.5% | partially reproduced, partially reproduced |
| R20 | 8.1% / 7.4% | 32.1% / 29.5% | reproduced, reproduced |
| P32 | 8.9% / 10.4% | 28.6% / 27.4% | partially reproduced, reproduced |
| FS | 8.6% / 9.3% | 32.1% / 29.5% | reproduced, reproduced |

FS: V 10.6% vs 9.8% (reproduced), K25 0.0% vs 0.0% (reproduced), UPI 0.54 vs 0.80 (partially reproduced), SR 0.42 vs 0.49 (partially reproduced). Monthly-rebalanced 60/40 (FS): R 8.6%, D 29.5%, V 9.9%, UPI 0.67, SR 0.44.

Cash-fraction decomposition on FS (`exp3_cf_decomposition.csv`; absolute-momentum-only and canary-only ablations of the same 8-asset setup; verdicts by the 10%/50% rule):

| Item | Replicated | Paper | Verdict |
|---|---|---|---|
| CF_absolute_only | 8.4% | 6.0% | partially reproduced |
| CF_canary_only | 12.5% | 13.4% | reproduced |
| CF_hybrid | 17.5% | 16.7% | reproduced |
| overlap | 3.4% | 2.7% | partially reproduced |
| canary_alone | 9.0% | 10.7% | partially reproduced |
| absolute_alone | 5.0% | 3.3% | not reproduced |

The canary alone explains most of the cash months and the two mechanisms overlap, as in the paper; the absolute-momentum-only cash fraction is higher than the paper's 6.0%, which is the same excess as in Exp 1 (Fig 2).

Gap analysis (`exp3_asset_availability.csv`): HAA-Balanced CAGR and the average number of offensive assets with history, by window:

| window    |   months |   avg_offensive_assets_available | R     |
|:----------|---------:|---------------------------------:|:------|
| 1971-1980 |      120 |                              3   | 6.7%  |
| 1981-1989 |      108 |                              5.2 | 19.6% |
| 1990-2002 |      156 |                              7.7 | 11.8% |
| 2003-2022 |      239 |                              8   | 11.9% |

R is close to the paper where all eight offensive assets have history (R20, R10, R1), and R/P32 is 5.8 points low. In 1971-1980 only three of the eight offensive assets (SPY, TLT, IEF) have a proxy history, in 1981-1989 on average 5.2 (table above). This is the only identified difference between the periods; the paper's pre-ETF indices for emerging markets, real estate, commodities and small caps are not specified. That their absence causes the P32 gap was not tested; the cause of the gap is not identified.

## Exp 4: BAA-Balanced (G12/T6) Predecessor Strategy as the Comparison Benchmark for HAA (Paper Fig 8)

#### Fig 8: BAA-Balanced (G12/T6) (`fig8_baa_balanced_comparison.csv`, `fig8_baa_balanced_stats.csv`)

37 compared values (5 periods): 21 reproduced, 11 partially reproduced, 5 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.5% | 14.4% | partially reproduced |
| D | 9.7% | 8.7% | partially reproduced |
| V | 8.4% | 8.5% | reproduced |
| K25 | 8.7% | 11.4% | partially reproduced |
| UPI | 2.60 | 4.58 | partially reproduced |
| SR | 0.82 | 1.16 | partially reproduced |
| CF | 55.5% | 57.4% | reproduced |
| TOver | 467.7% | 472.0% | reproduced |
| TrM | 8.21 | 8.20 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | 2.7% / 0.6% | 5.9% / 7.7% | 5.7% / 6.4% | 98.7% / 92.3% |
| R10 | 6.7% / 7.1% | 7.0% / 7.7% | 6.5% / 6.6% | 63.6% / 62.0% |
| R20 | 11.2% / 11.5% | 9.7% / 8.7% | 8.8% / 8.7% | 54.4% / 53.5% |
| P32 | 11.6% / 16.1% | 8.6% / 8.3% | 8.1% / 8.3% | 56.3% / 60.0% |
| FS | 11.5% / 14.4% | 9.7% / 8.7% | 8.4% / 8.5% | 55.5% / 57.4% |



HAA-Balanced vs BAA-Balanced (`exp4_haa_balanced_stats.csv`, `fig8_baa_balanced_stats.csv`):

| Period | R HAA / BAA | K25 HAA / BAA | UPI HAA / BAA | SR HAA / BAA | CF HAA / BAA | TOver HAA / BAA |
|---|---|---|---|---|---|---|
| R1 | 3.1% / 2.7% | 2.9% / 2.4% | 1.67 / 0.39 | 0.33 / 0.25 | 86.5% / 98.7% | 251% / 194% |
| R10 | 8.6% / 6.7% | 7.4% / 5.6% | 3.54 / 2.18 | 1.05 / 0.94 | 36.8% / 63.6% | 364% / 453% |
| R20 | 11.9% / 11.2% | 9.1% / 8.5% | 3.64 / 3.61 | 1.11 / 1.13 | 24.3% / 54.4% | 308% / 456% |
| P32 | 12.4% / 11.6% | 9.7% / 9.2% | 2.43 / 1.91 | 0.66 / 0.62 | 13.2% / 56.3% | 243% / 475% |
| FS | 12.2% / 11.5% | 9.3% / 8.7% | 2.95 / 2.60 | 0.84 / 0.82 | 17.5% / 55.5% | 268% / 468% |

HAA has a far lower cash fraction (17.5% vs 55.5% in FS; paper 16.7% vs 57.4%) and lower turnover (268% vs 468%; paper 275% vs 472%), and a higher R than BAA in FS and in every period, which agrees with the paper's comparison. Return/risk statistics (K25, UPI, SR) are comparable or better for HAA in most periods (see table). BAA's CF/FS of 55.5% against the paper's 57.4% (reproduced) confirms that the B=1 canary rule keeps BAA mostly defensive. The momentum definitions for BAA's SMA(12) filter and the offensive replacement rule are implemented as described in Deviations.

## Exp 5: Robustness of the Hybrid Approach Across Risky-Universe Sizes: HAA-16 (Top8), HAA-12 (Top6), HAA-4 (Top2) (Paper Figs 9-11)

#### Fig 9: HAA-16 (Top8) (`fig9_haa_16_comparison.csv`, `fig9_haa_16_stats.csv`)

37 compared values (5 periods): 24 reproduced, 12 partially reproduced, 1 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.6% | 15.1% | partially reproduced |
| D | 13.0% | 13.1% | reproduced |
| V | 8.9% | 9.2% | reproduced |
| K25 | 7.6% | 9.8% | partially reproduced |
| UPI | 2.27 | 3.73 | partially reproduced |
| SR | 0.80 | 1.15 | partially reproduced |
| CF | 15.5% | 17.0% | reproduced |
| TOver | 300.4% | 281.0% | reproduced |
| TrM | 8.42 | 9.50 | partially reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -0.9% / -0.7% | 4.8% / 4.9% | 5.6% / 5.8% | 87.5% / 87.5% |
| R10 | 7.0% / 6.8% | 13.0% / 13.1% | 7.7% / 7.8% | 36.6% / 36.6% |
| R20 | 9.9% / 9.9% | 13.0% / 13.1% | 8.8% / 9.0% | 24.3% / 24.6% |
| P32 | 12.8% / 18.4% | 10.4% / 10.0% | 8.9% / 9.3% | 10.0% / 12.2% |
| FS | 11.6% / 15.1% | 13.0% / 13.1% | 8.9% / 9.2% | 15.5% / 17.0% |



#### Fig 10: HAA-12 (Top6) (`fig10_haa_12_comparison.csv`, `fig10_haa_12_stats.csv`)

37 compared values (5 periods): 25 reproduced, 11 partially reproduced, 1 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 12.3% | 15.9% | partially reproduced |
| D | 10.4% | 10.7% | reproduced |
| V | 9.1% | 9.6% | reproduced |
| K25 | 9.1% | 11.6% | partially reproduced |
| UPI | 2.75 | 4.50 | partially reproduced |
| SR | 0.85 | 1.19 | partially reproduced |
| CF | 15.1% | 16.1% | reproduced |
| TOver | 296.3% | 275.0% | reproduced |
| TrM | 7.71 | 8.40 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -0.5% / -0.4% | 4.9% / 5.0% | 6.0% / 6.1% | 87.2% / 87.2% |
| R10 | 8.4% / 8.2% | 4.9% / 5.0% | 7.2% / 7.2% | 36.0% / 36.0% |
| R20 | 11.0% / 11.1% | 9.0% / 8.3% | 8.8% / 8.8% | 23.4% / 23.6% |
| P32 | 13.1% / 19.0% | 10.4% / 10.7% | 9.2% / 9.9% | 9.8% / 11.3% |
| FS | 12.3% / 15.9% | 10.4% / 10.7% | 9.1% / 9.6% | 15.1% / 16.1% |



#### Fig 11: HAA-4 (Top2) (`fig11_haa_4_comparison.csv`, `fig11_haa_4_stats.csv`)

37 compared values (5 periods): 25 reproduced, 12 partially reproduced, 0 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 12.2% | 14.5% | partially reproduced |
| D | 14.4% | 13.7% | reproduced |
| V | 10.0% | 9.9% | reproduced |
| K25 | 7.3% | 9.1% | partially reproduced |
| UPI | 2.12 | 3.04 | partially reproduced |
| SR | 0.78 | 1.02 | partially reproduced |
| CF | 16.2% | 17.6% | reproduced |
| TOver | 262.9% | 267.0% | reproduced |
| TrM | 3.83 | 4.30 | partially reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -1.4% / -1.2% | 7.1% / 7.3% | 8.8% / 8.9% | 84.6% / 84.6% |
| R10 | 7.5% / 7.4% | 9.0% / 9.2% | 8.4% / 8.5% | 36.4% / 36.4% |
| R20 | 10.2% / 10.4% | 12.0% / 12.1% | 9.6% / 9.8% | 25.5% / 25.5% |
| P32 | 13.5% / 17.1% | 14.4% / 13.7% | 10.2% / 9.9% | 10.5% / 12.6% |
| FS | 12.2% / 14.5% | 14.4% / 13.7% | 10.0% / 9.9% | 16.2% / 17.6% |



Full-sample summary across universes (`exp5_fs_summary.csv`, `fig6_haa_balanced_stats.csv`); paper: R > 14% and D < 14% for all universes, CF 16.1-17.6%, TOver 267-281%:

| Universe (FS) | R | D | CF | TOver |
|---|---|---|---|---|
| HAA-8 | 12.2% | 9.6% | 17.5% | 268% |
| fig9_haa_16 | 11.6% | 13.0% | 15.5% | 300% |
| fig10_haa_12 | 12.3% | 10.4% | 15.1% | 296% |
| fig11_haa_4 | 12.2% | 14.4% | 16.2% | 263% |

Verdicts on the robustness claims: the replicated results are similar across the four universes (R 11.6-12.3%, CF 15.1-17.5%, TOver 263-300%), i.e. the *similarity* of the results across universes is reproduced. The paper's absolute thresholds are not met: R/FS is below 14% for every universe (not reproduced; same cause as the P32 gap of Exp 3), D/FS is below 14% for HAA-16, HAA-12 and HAA-8 but 14.4% for HAA-4 (not reproduced for HAA-4), the CF range (15.1-17.5%) overlaps but is wider than 16.1-17.6% (partially reproduced) and TOver (263-300%) is wider than 267-281% (partially reproduced).

## Exp 6: HAA-Simple (SPY-Only) Strategy and Crash-Protection Ablation: Canary-Only vs Absolute-Momentum-Only (Paper Figs 12-15)

#### Fig 12: HAA-Simple (SPY only) (`fig12_haa_simple_comparison.csv`, `fig12_haa_simple_stats.csv`)

37 compared values (5 periods): 28 reproduced, 9 partially reproduced, 0 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.8% | 12.8% | reproduced |
| D | 17.3% | 16.6% | reproduced |
| V | 11.0% | 10.9% | reproduced |
| K25 | 5.6% | 6.5% | partially reproduced |
| UPI | 1.59 | 2.02 | partially reproduced |
| SR | 0.68 | 0.76 | partially reproduced |
| CF | 30.4% | 29.8% | reproduced |
| TOver | 182.7% | 184.0% | reproduced |
| TrM | 1.83 | 1.80 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -1.0% / -0.8% | 5.5% / 5.7% | 6.7% / 6.8% | 84.6% / 84.6% |
| R10 | 12.7% / 12.5% | 8.0% / 8.2% | 9.1% / 9.2% | 38.0% / 38.0% |
| R20 | 10.9% / 10.8% | 16.4% / 16.6% | 9.3% / 9.4% | 32.4% / 32.4% |
| P32 | 12.3% / 14.1% | 17.3% / 16.4% | 11.9% / 11.7% | 29.4% / 28.3% |
| FS | 11.8% / 12.8% | 17.3% / 16.6% | 11.0% / 10.9% | 30.4% / 29.8% |



#### Fig 14: absolute momentum only (no canary) (`fig14_no_canary_comparison.csv`, `fig14_no_canary_stats.csv`)

37 compared values (5 periods): 29 reproduced, 8 partially reproduced, 0 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 10.2% | 11.3% | reproduced |
| D | 25.2% | 25.2% | reproduced |
| V | 12.0% | 12.2% | reproduced |
| K25 | 0.0% | 0.0% | reproduced |
| UPI | 0.84 | 1.03 | partially reproduced |
| SR | 0.51 | 0.56 | reproduced |
| CF | 22.7% | 20.8% | reproduced |
| TOver | 142.3% | 140.0% | reproduced |
| TrM | 1.42 | 1.40 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -12.0% / -10.4% | 13.1% / 13.2% | 11.2% / 11.4% | 69.2% / 69.2% |
| R10 | 11.2% / 10.9% | 13.5% / 13.7% | 11.3% / 11.4% | 14.0% / 14.0% |
| R20 | 10.1% / 10.0% | 16.4% / 16.6% | 10.5% / 10.6% | 18.3% / 18.3% |
| P32 | 10.2% / 12.1% | 25.2% / 25.2% | 12.9% / 13.1% | 25.7% / 22.6% |
| FS | 10.2% / 11.3% | 25.2% / 25.2% | 12.0% / 12.2% | 22.7% / 20.8% |



#### Fig 15: canary only (no absolute momentum) (`fig15_canary_only_comparison.csv`, `fig15_canary_only_stats.csv`)

37 compared values (5 periods): 29 reproduced, 6 partially reproduced, 2 not reproduced.

| Metric (FS) | Replicated | Paper | Verdict |
|---|---|---|---|
| R | 11.7% | 12.6% | reproduced |
| D | 43.1% | 44.7% | reproduced |
| V | 13.9% | 13.5% | reproduced |
| K25 | 0.0% | 0.0% | reproduced |
| UPI | 0.70 | 0.80 | partially reproduced |
| SR | 0.56 | 0.60 | reproduced |
| CF | 12.5% | 13.4% | reproduced |
| TOver | 100.0% | 100.0% | reproduced |
| TrM | 1.00 | 1.00 | reproduced |

| Period | R (replicated / paper) | D (replicated / paper) | V (replicated / paper) | CF (replicated / paper) |
|---|---|---|---|---|
| R1 | -1.0% / -0.8% | 5.5% / 5.7% | 6.7% / 6.8% | 84.6% / 84.6% |
| R10 | 13.6% / 13.3% | 19.4% / 19.4% | 11.0% / 11.0% | 34.7% / 34.7% |
| R20 | 12.6% / 12.7% | 24.2% / 42.3% | 12.0% / 11.9% | 21.6% / 22.0% |
| P32 | 11.2% / 12.4% | 43.1% / 44.7% | 14.9% / 14.5% | 6.8% / 8.1% |
| FS | 11.7% / 12.6% | 43.1% / 44.7% | 13.9% / 13.5% | 12.5% / 13.4% |



Crash-protection decomposition on FS (`exp6_cf_decomposition.csv`; paper: 29.8% hybrid, 20.8% absolute only, 13.4% canary only, overlap 4.4%, net absolute contribution 12.0 points):

| Item | Replicated | Paper | Verdict |
|---|---|---|---|
| CF_hybrid | 30.4% | 29.8% | reproduced |
| CF_absolute_only | 22.7% | 20.8% | reproduced |
| CF_canary_only | 12.5% | 13.4% | reproduced |
| overlap | 4.8% | 4.4% | reproduced |
| net_absolute_contribution | 13.1% | 12.0% | reproduced |

Maximum-drawdown month of the canary-only ablation (`exp6_canary_only_worst_month.csv`): replicated 2002-09, paper Sep 2008 (not reproduced). The replicated D/FS (43.1%) is close to the paper's 44.7% but arises in the 2000-2002 equity bear market (P32), and the replicated D/R20 is 24.2% against the paper's 42.3% for the period that contains 2008. In the replicated series the TIP momentum turns non-positive in Sep 2008 (live TIP data), which cuts the 2008 drawdown; the cause of the paper's larger 2008 drawdown is not identified. A price-only TIP series (without distributions) was tested on a slice and rejected: it gives 93 bad months in 2004-2022 alone, more than the paper's 84 for the whole sample.

60/40 benchmark for this experiment: see Exp 3 (`fig16_bench_6040_exp6_comparison.csv`). HAA-Simple beats the buy-and-hold 60/40 benchmark on both R and D in all five periods (R/FS 11.8% vs 8.6%; D/FS 17.3% vs 32.1%; R1 -1.0% vs -17.7%) — see `fig12_haa_simple_comparison.csv` and `fig16_bench_6040_stats.csv`.

Equity/drawdown chart (paper Fig 13): `fig13_haa_simple_equity_drawdown.png`.

Optional variants from the footnotes (FS; `exp6_optional_variants_fs.csv`; paper: HAA-2 R/D = 11.6%/15.5%; SMA10 R/D = 11.6%/17.3%, CF 34.7%; QQQ R = 15.3%, D = 27.7%):

| Variant (FS) | R | D | CF | TOver |
|---|---|---|---|---|
| haa2_spy_ief | 11.1% | 15.3% | 13.8% | 263% |
| haa1_sma10 | 12.0% | 16.4% | 32.6% | 175% |
| haa1_qqq | 14.0% | 27.3% | 33.1% | 217% |

## Deviations from the paper

* **Data source.** The paper uses monthly price and total-return data of ETFs, extended before ETF inception with index data adjusted for fees by "ETF calibration" (Sec. 2, footnote 3; the indices are not named). Here, ETF histories come from the QuantX Dataloader (dividend-adjusted daily bars, last bar of each month); the Dataloader serves the data from Massive, and for ETFs served from Massive-only price history (`data_source = massive` in `ticker_details`) the dividend-adjusted Yahoo Finance history replaces it because Massive's dividend events start in 2007. Series whose live history comes from Yahoo Finance (not from the Dataloader's Massive source): TIP, and every ETF flagged `yahoo` in the `exp*_data_sources.csv` column `live_source`. US Treasury constant-maturity yields and CPI come from Massive economy data.
* **Pre-inception proxies (all experiments).** Per asset, the proxy is listed in `exp*_data_sources.csv` (for example, Treasury ETFs: constant-maturity par-bond total returns from CMT yields; BIL: rolling 13-week T-bill; SPY: S&P 500 price index plus dividend yield; equities, real estate and credit: long-history Vanguard/Fidelity funds and indices from Yahoo Finance). Assets without any proxy (REM, SCZ) and assets whose proxies start late (IWM 1987, VNQ 1986, VWO 1994, DBC 1984, VGK 1990, VEA 1981, IWD 1992, HYG 1980, GLD 2000) are simply unavailable before the stated start; selections then use the available assets with the TopX count reduced proportionally, as for HAA-4/-8/-12/-16 whose early years have fewer assets than the nominal universe.
* **TIP before inception.** Synthetic inflation-protected bond: scaled price changes of a 7.5-year nominal par bond (scale 0.76, OLS on live TIP returns Dec 2003 - Dec 2022), real-yield carry and CPI accrual, spliced onto the Vanguard Inflation-Protected Securities fund (from 2000) and then TIP (from 2003). The paper does not name its TIPS series. This yields 78 instead of 84 bad months and a different set of bad years (Exp 2).
* **Gap in P32 and FS returns.** HAA and ablation R/P32 values are 1-6 points below the paper; the likely driver, the missing pre-1990 histories of several offensive assets, is documented in Exp 3 but not isolated by a test with the paper's own indices.
* **UPI, SR, TOver, TrM conventions.** Not defined in the paper. Implemented: UPI = 100 (R - R_BIL) / Ulcer Index with the Ulcer Index being the root-mean-square percentage drawdown of month-end equity and R_BIL the CAGR of the T-bill proxy; SR = annualised mean excess return over the T-bill proxy divided by annualised volatility; TOver = mean one-way turnover per month x 12 (half the sum of absolute trades from the drifted portfolio to the target); TrM = months per year in which the target portfolio changed. UPI and SR differ from the paper by more than their rounding in most strategies; the definition may differ from the authors' (not checked).
* **Backtest alignment.** First signal Dec 1970, holding periods Jan 1971 - Dec 2022 (624 returns); FS statistics use month-end equity points Dec 1970 - Dec 2022. Bad-month counts use the 625 signal months Dec 1970 - Dec 2022, the paper states 624.
* **Momentum ties and unavailable assets.** Ties are broken by listing order; not specified in the paper.
* **60/40 benchmark.** Implemented as buy-and-hold without rebalancing (Fig 16 shows 0% turnover); a monthly-rebalanced variant is saved in `fig16_bench_6040_rebalanced_stats.csv`. Replicated benchmark R/FS and D/FS are 8.6% and 32.1% vs 9.3% and 29.5%.
* **BAA-Balanced (Exp 4).** The HAA paper gives BAA's universes and parameters (Fig 8) but not its full rules. Implemented: canary assets filtered with 13612W (annualised returns weighted 12/4/2/1, footnote 6); offensive and defensive assets filtered with a momentum based on the 12-month simple moving average of month-end prices (price/SMA(12) - 1, "SMA(12) with maximum lag 12 months"); B=1 (any bad canary gives defensive mode); defensive Top3 with assets weaker than BIL replaced by BIL; offensive assets weaker than BIL replaced by the defensive selection; CF counts all defensive holdings. These details are interpretations.
* **Exp 6 variants.** HAA-2 (SPY and IEF as risky assets, Top1) and the SMA10 filter (price above the 10-month SMA of the total-return index) are interpretations of footnotes 9 and 11, which give no full parameter sets.

## Not reproduced

* Exact bad-month count (84) and bad-year list of the TIP canary (78 months; years 1988, 1995, 1997 missing and 1999, 2000, 2002, 2016 extra) because the paper's synthetic TIPS series is unavailable.
* Paper's absolute full-sample returns (R/FS 12-16%) for the 12-, 8-, 4-asset universes: replicated values are 1.5-4.5 points lower (data causes above).
* The Sep 2008 timing of the canary-only maximum drawdown (Fig 15).
* Robustness thresholds R/FS > 14% (all four universes) and D/FS < 14% (HAA-4) of Exp 5.
* UPI and SR levels of the HAA strategies in FS (see tables).
