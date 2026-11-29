# Out-of-sample headline benchmark (fixture)

Synthetic chronological episodes with sealed holdout grading. Arms share proposal/backtest budgets via the existing `search_arms` implementations (offline `FallbackPlanner`, zero API cost). Tracks [AgentQuant #42](https://github.com/OnePunchMonk/AgentQuant/issues/42).

Reproduce: `python scripts/oos_headline_benchmark.py` (requires `pip install -e` AgentQuant). Evidence tier: `fixture_demo`. Raw rows: [results/oos_headline_benchmark.json](../results/oos_headline_benchmark.json).

## Run configuration

| Setting | Value |
| --- | --- |
| Seeds | 1, 2, 3, 4, 5 |
| Episodes per seed | 4 |
| OHLCV seed | 7 |
| Transaction cost (bps) | 5.0 |
| Model API cost (USD) | 0.00 |
| Graded cells per arm | 4 × 5 = 20 |

![Mean holdout return by arm](images/oos_headline_fixture.svg)

## Results

| Arm | Graded cells | Mean holdout net return | Stdev | Mean wall time (s) |
| --- | ---: | ---: | ---: | ---: |
| fixed | 20 | -0.09939146287941267 | 0.04462125483930503 | 0.0009381890296936036 |
| frozen_agent | 20 | 0.0477972511258718 | 0.06362821633955609 | 0.087543785572052 |
| grid_search | 20 | 0.03364693292659124 | 0.07574579461865893 | 0.007511913776397705 |
| mutation_evidence | 20 | 0.0477972511258718 | 0.06362821633955609 | 0.042089664936065675 |
| mutation_random | 20 | 0.0477972511258718 | 0.06362821633955609 | 0.04132552146911621 |
| random_search | 20 | 0.038017176347586 | 0.07354375685371957 | 0.006129825115203857 |

Interpretation: this table is a **wiring and fairness check**, not evidence that adaptive search beats frozen controls on real markets. A credible tie here is expected offline because the `FallbackPlanner` ignores prompt mutations ([#31](https://github.com/OnePunchMonk/AgentQuant/issues/31)). A historical walk-forward run with a live proposal model is preregistered in [HISTORICAL_OOS_HEADLINE.md](HISTORICAL_OOS_HEADLINE.md) and is not part of this fixture.
