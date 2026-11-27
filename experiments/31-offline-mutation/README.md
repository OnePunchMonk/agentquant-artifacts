# Issue #31: offline mutation wiring comparison

[Issue #31](https://github.com/OnePunchMonk/AgentQuant/issues/31) asks whether diagnosis-driven mutation improves research under matched resources and explicitly warns against interpreting offline fallback results as prompt learning. This bounded synthetic experiment tests the existing mechanisms as a wiring and measurement check, not the full issue acceptance criteria. Main package inspected at `b55ded7c3165492b43ed8b02a7528b9f23be2a51`. Preregistration was written before any run.

Hypothesis: evidence-conditioned mutation has higher mean held-out net return than random mutation. The diagnosis is the same deliberately fabricated high-drawdown fixture in every episode. Both arms receive one mutation and one offline agent invocation per episode, with one maximum agent iteration, independent memory, 5 bps costs, and zero LLM calls. The mutation record's `evaluation_budget: 2` is the existing function's default metadata; actual execution is one episode/agent invocation per arm and cell. The random mutation pool allows a no-op where the evidence arm avoids one, so the mutation distributions are not fully matched even though execution budgets are. No shuffled-evidence or frozen-agent arm was run; the experiment does not isolate the value of real diagnoses.

Each series has six nonoverlapping 220-bar development and 60-bar scoring windows. The candidate is selected on the current development episode only. The holdout is not used for selecting or changing mutations; prior prices may be used to warm up the chosen strategy. One fixed high-drawdown fixture supplies diagnosis without using any actual episode's holdout. Each seed's score is its mean over six episode returns. Uncertainty below is across eight seed-level averages, conditional on the episode set. The two synthetic series are separate datasets, not a sample of real markets.

| Episode set (data seed) | Evidence mean ± sample SD | Random mean ± sample SD | Paired difference mean ± SD | 95% seed bootstrap CI | Seed signs (+ / 0 / −) |
|---|---:|---:|---:|---:|---:|
| 4101, primary | -0.029622 ± 0.006849 | -0.029622 ± 0.006849 | 0.000000 ± 0.000000 | [0.000000, 0.000000] | 0 / 8 / 0 |
| 9103, replication | -0.055901 ± 0.006749 | -0.055901 ± 0.006749 | 0.000000 ± 0.000000 | [0.000000, 0.000000] | 0 / 8 / 0 |

Returns are fractions, not percentages. **Stable: no; inconclusive for the directional hypothesis.** The preregistered rule required at least 7/8 seeds of the same nonzero sign, a 95% seed-bootstrap interval excluding zero, and the same nonzero sign in the second set. All three conditions fail: 0/8 nonzero, CI [0, 0], replication difference 0. Identical scores are expected because offline `FallbackPlanner` does not consume the mutated prompts. They are not evidence of learning or of equal performance with a real prompt-consuming backend.

The run returned 192/192 outer scores and 960 reported candidate records (five per run). There were **20 internal holdout-evaluation failures** with insufficient warmup within the agent's development data, logged as 20 underlying backtest failures and 20 corresponding `Holdout evaluation failed` messages. These are the agent's internal checks, distinct from the outer untouched scoring windows; the outer `EpisodeResult` still reports `ok` and its candidate list reports zero failures because it does not include that internal failure. The raw log preserves the errors. This limits interpretation: the run cannot support a claim of 192 fully successful internal agent workflows. The 220-bar dev window also permits a 252-bar candidate to receive a zero Sharpe, which can affect selection. No retry or adjustment was made after observing this.

Variants tried: exactly two, evidence-conditioned and random, once each for every one of 2 sets × 8 seeds × 6 episodes; no additional configurations, exploratory runs, or retries. The random arm generated 48 `grid_search_default`, 24 `tool_aware_tuned_v2_learnings`, and 24 `research_informed` children; all 96 evidence children were `tool_aware_tuned_v2_learnings`. All attempts, mutation records, selected parameters and scores are in the JSON; the log retains internal warnings. The evidence fixture is stored through its generated diagnosis and is explicitly not a measured holdout.

Wall time: **8.73 seconds** in the measured Python run, including both sets. Hardware: macOS 26.5.2, arm64 CPU, 15 logical CPUs visible; single-thread limits set for BLAS/OpenMP, GPU hidden. Python 3.12.13 from the requested interpreter. CPU model unavailable from the sandbox. The run produced local `.agentquant/run_manifests` under the artifacts working directory through the existing agent; no main-package change was made.

Reproduce from the artifacts repo (this creates fresh local run manifests):

```sh
PYTHONPATH=/Users/aggar/AgentQuant PYTHONDONTWRITEBYTECODE=1 /Users/aggar/AgentQuant/.venv/bin/python experiments/31-offline-mutation/run.py > results/31-offline-mutation-run.log 2>&1
```

Outputs: `results/31-offline-mutation.json` and `results/31-offline-mutation-run.log`. Bootstrap uses 10,000 resamples of the eight paired seed means with seed 20261128. No proposed patch is warranted under the preregistered rule.
