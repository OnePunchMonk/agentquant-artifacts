# Historical Hypothesis Technique Comparison

This report is generated from the checked-in historical benchmark JSON. It reports each technique's **mean candidate holdout Sharpe within a regime**; it does not establish prospective performance or a statistically reliable winner.

- Benchmark: `hypothesis_techniques_public_historical_v2`; symbol: `SPY`.
- Regimes: 8; candidate budget: 4.
- Price source: Yahoo Finance via yfinance; SHA-256: `bd193c63fa370c277323ab76e16dd4a6a6ef40ddde881aa7de1c87948e84cf0e`.
- Cost model: fixed basis points per unit change in position; per-turnover cost: 5.0 bps.
- Each window uses a chronological 60/40 train/holdout split. Method rankings below use only holdout values.

## Per-regime comparison

Higher values rank first within that regime. Candidate counts vary by technique, so these are not equal sample-size comparisons.

| Regime | Full regime window | Train through | Train rows | Holdout rows | Technique | Candidate count | Mean candidate holdout Sharpe |
|---|---|---:|---:|---:|---|---:|---:|
| dotcom_bear | 2000-03-10–2002-10-09 | 2001-09-27 | 388 | 260 | hyde (top) | 2 | 0.522694 |
| dotcom_bear | 2000-03-10–2002-10-09 | 2001-09-27 | 388 | 260 | literature | 3 | 0.475693 |
| dotcom_bear | 2000-03-10–2002-10-09 | 2001-09-27 | 388 | 260 | ensemble | 2 | 0.383319 |
| dotcom_bear | 2000-03-10–2002-10-09 | 2001-09-27 | 388 | 260 | analytical | 2 | 0.155837 |
| housing_credit_crisis | 2007-10-09–2009-03-09 | 2008-08-12 | 213 | 143 | hyde (top) | 2 | 1.417584 |
| housing_credit_crisis | 2007-10-09–2009-03-09 | 2008-08-12 | 213 | 143 | literature | 4 | 0.854312 |
| housing_credit_crisis | 2007-10-09–2009-03-09 | 2008-08-12 | 213 | 143 | analytical | 2 | 0.291040 |
| housing_credit_crisis | 2007-10-09–2009-03-09 | 2008-08-12 | 213 | 143 | ensemble | 2 | 0.291040 |
| post_crisis_expansion | 2010-01-04–2015-12-31 | 2013-08-08 | 906 | 604 | hyde (top) | 2 | 0.348596 |
| post_crisis_expansion | 2010-01-04–2015-12-31 | 2013-08-08 | 906 | 604 | literature | 4 | 0.179706 |
| post_crisis_expansion | 2010-01-04–2015-12-31 | 2013-08-08 | 906 | 604 | ensemble | 2 | 0.136642 |
| post_crisis_expansion | 2010-01-04–2015-12-31 | 2013-08-08 | 906 | 604 | analytical | 2 | -0.864668 |
| volmageddon | 2018-01-26–2018-12-24 | 2018-08-13 | 138 | 92 | ensemble (top) | 3 | 0.167465 |
| volmageddon | 2018-01-26–2018-12-24 | 2018-08-13 | 138 | 92 | literature | 4 | 0.040461 |
| volmageddon | 2018-01-26–2018-12-24 | 2018-08-13 | 138 | 92 | analytical | 3 | -0.055949 |
| volmageddon | 2018-01-26–2018-12-24 | 2018-08-13 | 138 | 92 | hyde | 3 | -0.274014 |
| covid_crash_rebound | 2020-02-19–2020-12-31 | 2020-08-25 | 132 | 89 | literature (top) | 4 | 1.230787 |
| covid_crash_rebound | 2020-02-19–2020-12-31 | 2020-08-25 | 132 | 89 | analytical | 3 | 1.137653 |
| covid_crash_rebound | 2020-02-19–2020-12-31 | 2020-08-25 | 132 | 89 | ensemble | 3 | 1.137653 |
| covid_crash_rebound | 2020-02-19–2020-12-31 | 2020-08-25 | 132 | 89 | hyde | 3 | 0.692572 |
| inflation_rate_shock | 2022-01-03–2022-10-12 | 2022-06-21 | 117 | 79 | literature (top) | 4 | 0.088759 |
| inflation_rate_shock | 2022-01-03–2022-10-12 | 2022-06-21 | 117 | 79 | hyde | 3 | -0.064022 |
| inflation_rate_shock | 2022-01-03–2022-10-12 | 2022-06-21 | 117 | 79 | ensemble | 3 | -1.131266 |
| inflation_rate_shock | 2022-01-03–2022-10-12 | 2022-06-21 | 117 | 79 | analytical | 3 | -1.713090 |
| 2023_recovery | 2023-01-03–2023-12-29 | 2023-08-08 | 150 | 100 | hyde (top) | 3 | 0.165871 |
| 2023_recovery | 2023-01-03–2023-12-29 | 2023-08-08 | 150 | 100 | analytical | 3 | -0.347159 |
| 2023_recovery | 2023-01-03–2023-12-29 | 2023-08-08 | 150 | 100 | ensemble | 3 | -0.347159 |
| 2023_recovery | 2023-01-03–2023-12-29 | 2023-08-08 | 150 | 100 | literature | 4 | -0.638068 |
| 2024_expansion | 2024-01-02–2024-12-31 | 2024-08-07 | 151 | 101 | literature (top) | 4 | 1.825377 |
| 2024_expansion | 2024-01-02–2024-12-31 | 2024-08-07 | 151 | 101 | analytical | 3 | 1.592570 |
| 2024_expansion | 2024-01-02–2024-12-31 | 2024-08-07 | 151 | 101 | ensemble | 3 | 1.592570 |
| 2024_expansion | 2024-01-02–2024-12-31 | 2024-08-07 | 151 | 101 | hyde | 3 | -0.427737 |

## Across-regime summary

The aggregate is an unweighted average of the regime-level means above; it is not pooled across daily returns. `Top` counts exact-within-rounding ties (1e-6 tolerance).

| Technique | Regimes with results | Macro mean Sharpe | Median regime Sharpe | Top regimes |
|---|---:|---:|---:|---:|
| analytical | 8 | 0.024529 | 0.049944 | 0 |
| ensemble | 8 | 0.278783 | 0.229253 | 1 |
| hyde | 8 | 0.297693 | 0.257234 | 4 |
| literature | 8 | 0.507128 | 0.327699 | 3 |

## Limits

These descriptive results use one public symbol, fixed historical windows, a static parameter catalog, and overlapping proposals. A technique's higher score in this table is not evidence that its generator caused the score difference. Candidate-level dependence and repeated strategy variants are not adjusted for; no confidence intervals or significance tests are reported. The literature arm is based on the repository's dated summary corpus, and HyDE is a deterministic template generator in this benchmark.

Source: [`hypothesis_techniques_spy.json`](../results/hypothesis_techniques_spy.json).
