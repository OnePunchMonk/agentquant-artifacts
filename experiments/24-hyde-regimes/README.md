# Offline provider-HyDE retrieval fixture (#24)

## Preregistered protocol (before execution)

Question: does the provider-backed generator's output improve retrieval of a planted relevant evidence item compared with direct lexical retrieval of the regime query? This is a wiring and retrieval fixture, not an evaluation of a real model or trading outcomes.

- Use `ProviderHydeGenerator` with an injected deterministic OpenAI-compatible stub. The stub performs no network access and emits one canonical momentum proposal with a handcrafted, regime-specific expanded description. The plain baseline uses the regime query directly. Both rank the same visible evidence with `LexicalSimilarity`, one top result per query. No future evidence is eligible.
- Two independently constructed synthetic vocabularies (A and B), each with four regime queries, one planted relevant item and three distractors per query. Seeds 7, 11, 19, 23, 29, 31, 37, 41 determine deterministic distractor assignment and ordering; datasets are synthetic and hand-authored, not samples of market data.
- Primary metric: top-1 planted-evidence hit rate averaged over the four queries for each seed. Delta = provider-HyDE minus plain retrieval. Each arm has the same corpus and retrieval budget. Report all per-query records, counts, latency, and stub call counts. API cost is zero; latency is local and not representative of provider latency.
- Bootstrap 95% percentile CI on the eight seed-level paired deltas, 10,000 resamples, RNG seed 20261129, separately per dataset. Seeds share handcrafted templates and are not independent real-world datasets; CI is a descriptive fixture diagnostic only.
- **Decision rule:** promote for further investigation only if at least seven of eight seed deltas have the same strictly nonzero sign, the bootstrap CI excludes zero in that direction, and dataset B agrees in direction and meets the same rule. Otherwise the decision is inconclusive; a negative result is not a promotion of HyDE. This does not authorize production promotion, establish real-model performance, or satisfy live validation.
- Record missing/invalid output as a miss; never drop a seed. Save raw results, script, and inputs. No live LLM calls, keys, or real market data.

Run from this directory with `PYTHONPATH=/Users/aggar/AgentQuant /Users/aggar/AgentQuant/.venv/bin/python run.py`. The output is `results.json`. This protocol was written before the experiment ran.

## Observed result

Both A and B gave provider-stub top-1 hit rate **32/32** and plain retrieval **0/32**. All eight seed deltas were +1.0 on each dataset; the specified seed bootstrap returned [1.0, 1.0]. The fixture decision rule is mechanically satisfied for further investigation. There were 64 stub calls, zero API calls, and zero provider spend.

**Interpretation:** This is not evidence of a statistically significant real-world improvement. The stub descriptions were handcrafted from the same vocabulary as the target documents, and distractors deliberately repeat the baseline query. The seeds only shuffle ordering, while deterministic ranking breaks ties by evidence ID. Consequently, the eight seed results are repetitions of the same four comparisons, not independent replications; dataset B was also hand-constructed under the same recipe. The degenerate bootstrap interval describes the fixture, not uncertainty over real queries or provider outputs. This experiment verifies the provider adapter and retrieval wiring under a favorable synthetic example; it cannot determine which approach works better on natural evidence. No change to the production package is justified by this result.

Raw query-level results and local latency are in [results.json](results.json). The comparison uses retrieval hit rate, not strategy Sharpe or a backtest.
