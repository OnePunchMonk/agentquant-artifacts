# Issue #48: synthetic paired max-T calibration

**Result:** the pre-registered descriptive calibration criterion passes in both simulated distributions. This is not proof that the gate controls false promotions in real data, with other trial counts or sample sizes, or under temporal dependence. Results are illustrative synthetic evidence. No code patch is justified by this experiment; DSR was not tested. The low observed power is a measurement, not evidence of an implementation bug.

Each cell uses 240 independently simulated search families, each comprising an incumbent and five candidates with 10 observations apiece. We select the highest sample-mean candidate and then evaluate it. The same data and selection are used for the fixed-margin baseline, which knows the true variance but ignores multiple testing. `0`, `0.5`, `1` and `2` refer to signal size in units of the population standard error of a paired difference. An alternative is counted as a correct discovery only if the actual shifted candidate is selected and promoted. Rates below are percentages; numerator / 240 is shown for the gate.

| Synthetic set | Effect (SE) | Gate: any promotion | Gate: correct discovery | Fixed margin: any promotion | Fixed margin: correct discovery |
|---|---:|---:|---:|---:|---:|
| Normal | 0 | 3.33% (8) | — | 12.50% | — |
| Normal | 0.5 | 4.58% (11) | 3.75% (9) | 20.83% | 8.33% |
| Normal | 1 | 7.50% (18) | 6.25% (15) | 27.92% | 20.83% |
| Normal | 2 | 23.33% (56) | 22.92% (55) | 62.50% | 60.42% |
| Centered exponential | 0 | 2.50% (6) | — | 17.50% | — |
| Centered exponential | 0.5 | 4.17% (10) | 1.25% (3) | 26.25% | 10.00% |
| Centered exponential | 1 | 10.42% (25) | 7.92% (19) | 33.33% | 20.00% |
| Centered exponential | 2 | 27.08% (65) | 26.25% (63) | 62.50% | 57.50% |

The 95% Wilson intervals for the gate's null promotion rates are **1.70%–6.44%** for normal and **1.15%–5.35%** for exponential. Both point estimates lie in the pre-registered 2%–8% interval, and both intervals contain 5%, so the specific calibration rule passes. These intervals also permit rates outside the tolerance. The comparator has substantial family-wise false positives under these exact conditions; its power cannot be interpreted without that difference in false-positive rate. No comparative superiority test was preregistered or claimed.

The experiment ran all preregistered conditions once, with no setup revisions or unreported variants. It exercises `Gate.evaluate` with an in-memory ledger shim, so neither ledger persistence nor integrity is tested. It does not evaluate error-trial accounting, missing or mismatched seed identities, correlated or time-dependent observations, the Sharpe/DSR path, protected regressions, other sample sizes, or an end-to-end promotion pipeline. Selection here is by maximum raw candidate mean; other selection strategies could behave differently. The 1,200 null candidates per set are arranged in 240 five-candidate families, and do not establish every requirement of the issue's 1,000-null-candidate protocol. Both synthetic sets were specified before execution and neither was tuned against.

## Reproduction

From the artifacts repository, with the main checkout at the user-specified path:

```sh
PYTHONPATH=/Users/aggar/AgentQuant /Users/aggar/AgentQuant/.venv/bin/python experiments/48-gate-calibration/run.py
```

**Issue #48 1k-null supplement:** faster gate-only sweep (one decision per family):

```sh
PYTHONPATH=/Users/aggar/AgentQuant python scripts/gate_power_study.py --null-families 1000 --bootstrap 999
```

Writes `results/gate_null_monte_carlo.json` (CPU-heavy; use a smaller `--null-families` for smoke tests).

The script sets `AGENTQUANT_RUNS_DIR` to a fresh temporary directory before importing `src`. It overwrites `results/calibration.json`; preserve it separately if comparing runs. The JSON contains all score vectors, selected candidates, bootstrap seeds, decisions and summaries. Source checkout HEAD was `e87338241fffba04db157f3c71b3b01dc994810c`; `src/gate` had no tracked modifications at inspection. Python 3.12.13, NumPy 1.26.4, macOS 26.5.2, arm64 CPU, CPU only. The simulation took **22.79 seconds** wall time; CPU model and memory capacity were not available through the sandbox. The JSON records a SHA-256 of the script. No package installs or main-repository edits were made.
