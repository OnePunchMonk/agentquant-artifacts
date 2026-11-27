# AgentQuant engineering benchmark: mocked, CPU-only

These are illustrative system measurements on synthetic data, not real-world performance or strategy evidence. Main package revision `4384953c0a2efbd4511ec7a439ec269a5fa6b2d1`; Apple M5 Pro, 15 cores, 24 GB RAM, macOS 26.5.2, Python 3.12.13. Hardware came from system_profiler. The source checkout had an existing untracked `desktop_app.py`; it was not changed. No package files were modified.

All scripts set `AGENTQUANT_RUNS_DIR` to a temporary directory before package imports, remove API keys, set offline mode and install a Python audit hook rejecting socket connections. They use seeded data, temporary databases and cleanup. Some initial measurements ran concurrently and CPU contention is visible, especially the 200/800 ms agent runs and early evaluator timings. Results are not isolated capacity estimates. Latencies use perf_counter, an untimed warmup and at least five observations; p95 with n=5 is the maximum. `tracemalloc` is disabled during latency reads and enabled separately for graph peak; bulk growth writes are timed with tracemalloc enabled, while the write microbenchmark is not. macOS ru_maxrss is process lifetime high-water bytes and includes prior work. Raw samples and settings are in `results/engineering-*.json`.

## 1. Memory service

100 distinct configs repeating across trials; half the rows are visible under the cutoff. Read timings in ms are median / p95. Disk size is after WAL checkpoint. Graph peak is additional allocations traced during one full graph query, not whole-process RSS.

| Trials | Write ms/trial* | DB KB/1k | visible | visible as-of | beliefs | beliefs as-of | graph | graph as-of | graph traced peak MB | process peak RSS MB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0.795 | 696.3 | 1.23 / 1.25 | 0.80 / 0.87 | 1.53 / 1.97 | 0.99 / 1.03 | 4.60 / 4.65 | 2.63 / 2.68 | 0.8 | 39.7 |
| 1,000 | 0.351 | 311.3 | 9.06 / 9.13 | 4.54 / 4.65 | 11.29 / 11.37 | 6.06 / 6.22 | 36.96 / 40.12 | 18.81 / 19.50 | 5.3 | 50.1 |
| 10,000 | 0.368 | 263.4 | 93.36 / 108.61 | 46.96 / 49.22 | 118.38 / 121.27 | 61.94 / 64.25 | 414.29 / 423.16 | 199.08 / 200.93 | 51.6 | 141.6 |
| 50,000 | 0.386 | 264.6 | 540.38 / 546.64 | 253.25 / 262.46 | 672.31 / 758.77 | 350.47 / 357.50 | 2532.11 / 2670.45 | 1210.47 / 1257.20 | 258.4 | 590.2 |

*Write per trial is the elapsed incremental `record_trials` call divided by new rows, one aggregate per size, not an independent percentile. Separate warm-repeat microbenchmark:

| API / experiment | Size | median / p95 ms |
|---|---:|---:|
| record_trial | 1 | 0.55 / 0.65 |
| record_trials public API | 100 | 55.16 / 68.49 |
| single transaction executemany prototype | 100 | 2.26 / 3.14 |

The batch API loops over individual transactions; the separate prototype uses the same row serialization and schema but one commit, and is **24.4x faster** in this narrow benchmark, not a deployed fix. At 10k to 50k, graph time rises 6.1x for 5x data, consistent with near-linear to n log n rebuild/sort, not enough evidence to distinguish these asymptotes; no quadratic claim. Memory and read latency do not fail at 50k but graph is impractical for a subsecond budget. Scope filters and cutoff selectivity matter: the half-visible cutoff roughly halves work. A storage index alone cannot remove full row materialization and Python graph reconstruction.

## 2. Machinery accuracy

| Check | Synthetic result | Interpretation |
|---|---|---|
| Point-in-time, 1,000 cutoffs | 2,091 leaked visible rows / 121,549 (1.72%); 949/1,000 queries | **Failure**: all 2,091 leaks are from the 10% of records with missing OOS Sharpe and populated future OOS fields; 0 complete-record leaks. Leaking queries are not independent; rates depend on fixture. |
| Graph retrieval, k=10 nodes | 3/3 evidence trials relevant; 15% of 20 planted trials found | Node results can expose several evidence trials and are not trial precision@10. Categorical regime, not vector nearest-neighbor; one planted query. |
| Regime-weighted beliefs, k=10 | precision 100%; recall 50% | 20 near vs 180 far, one query; belief ranking is a component of recall, not a separate end-to-end recall quality test. |
| Deflated belief good-config rank, N=10 / 100 / 1,000 | 1 / 1 / 2 | One seeded draw per size; all good shrunk scores are negative. Rank alone does not establish calibrated probabilities. |
| Ledger tampering | 200/200 single-bit byte flips detected | Trusted head and count supplied; decoding errors counted as detection. Does not test adversarial rehashing, unanchored truncation, or every mutation. |
| Gate null (score) | 1/50 promoted (2%) | 12 paired seeds, 999 bootstrap draws, delta 0, protected scores supplied; n_obs=252. |
| Gate edge (score) | 50/50 promoted (100%) | 12 paired seeds, 999 bootstrap draws, delta 1.2, protected scores supplied; n_obs=252. |
| Gate null_sharpe (validation_sharpe) | 0/50 promoted (0%) | 12 paired seeds, 999 bootstrap draws, delta 0, protected scores supplied; n_obs=252. |
| Gate edge_sharpe (validation_sharpe) | 49/50 promoted (98%) | 12 paired seeds, 999 bootstrap draws, delta 1.2, protected scores supplied; n_obs=252. |

The gate fixture is small: 50 cases per condition, one candidate against an incumbent, and a very large planted edge. These rates do not establish general false-positive control or sensitivity under realistic multiple testing. The Sharpe rows exercise the default DSR hurdle; the score rows exercise the bootstrap-only path.

**Bug and repro:** `MemoryService.visible_trials` skips all OOS blanking when `oos_sharpe is None`. `Trial` accepts partial OOS fields, so a record with a future `oos_end` and `oos_failure_mode` leaks them through historical queries. `attach_oos` normally supplies a Sharpe, so this is specifically a partial/legacy or directly constructed record path, not a claim that standard attachment reproduces it. Run `engineering/repro_partial_oos_leak.py`. Blank every OOS field whenever its end date is unknown or after the cutoff, irrespective of Sharpe, and add regression coverage for partial records. This should eliminate the reproduced class of leak; no speedup claimed. Query market time is tested, not knowledge-time replay.

## 3. Agent loop

Actual `run_agent`, one iteration, five real momentum backtests and one real holdout on 500 seeded bars, 30 warmed runs per scenario. Mock planner emits structured grid proposals, sleeps for configured latency, and reports 500 input / 100 output tokens (override with AGENTQUANT_MOCK_INPUT_TOKENS and AGENTQUANT_MOCK_OUTPUT_TOKENS). A fresh database is used per scenario and grows within it. Sidecar case executes real offline assistant sidecars through the tool-enabled path, then falls back to the mock planner; the mock ignores sidecar context, so this measures execution overhead, not impact on model output. All 30 runs per scenario returned five results, passed the agent quality threshold and produced holdouts; this is not a gate promotion. Every latency table cell below is median / p95 in milliseconds; p95 uses the nearest-rank order statistic.

| Scenario | Run ms | analyze | hypothesize | backtest | reflect | holdout | store | memory nested | sidecars nested |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sidecar_False_latency_0ms | 34.13 / 36.85 | 10.69 / 11.94 | 0.34 / 0.39 | 17.48 / 19.60 | 0.00 / 0.00 | 3.58 / 3.86 | 1.45 / 1.61 | 5.01 / 6.08 | 0.00 / 0.00 |
| sidecar_True_latency_0ms | 39.00 / 52.35 | 10.56 / 15.35 | 4.40 / 7.15 | 17.63 / 28.52 | 0.00 / 0.01 | 3.66 / 4.10 | 1.48 / 1.69 | 8.85 / 16.67 | 4.08 / 6.85 |
| sidecar_False_latency_200ms | 278.42 / 283.24 | 14.74 / 22.24 | 205.68 / 205.74 | 46.20 / 52.22 | 0.01 / 0.01 | 5.81 / 6.74 | 2.21 / 3.06 | 8.15 / 10.17 | 0.00 / 0.00 |
| sidecar_False_latency_800ms | 875.24 / 886.72 | 14.11 / 16.99 | 804.75 / 805.75 | 48.24 / 55.61 | 0.01 / 0.01 | 5.98 / 7.24 | 2.24 / 2.67 | 8.10 / 10.33 | 0.00 / 0.00 |

At 0 ms, backtest node is 51% of median run time and instrumented memory 15%; memory is nested within nodes, sidecars within hypothesize and graph search within both. Do not sum these columns; ratios of separate medians are approximations. Sidecars add 4.9 ms to the median, with 4.1 ms in the nested sidecar timer. The larger non-LLM overhead in the 200/800 ms runs coincided with other benchmark processes; avoid interpreting their difference as latency causation.

| Shared SQLite, threads | median batch ms / p95 | runs/s | persisted trials | errors reported |
|---:|---:|---:|---|---:|
| 1 | 31.83 / 34.43 | 31.4 | [5, 10, 15, 20, 25] | 0 |
| 2 | 71.13 / 71.76 | 28.1 | [35, 45, 55, 65, 75] | 0 |
| 4 | 169.12 / 175.29 | 23.7 | [95, 115, 135, 155, 175] | 0 |

Five batches per thread count. WAL is requested by memory connections, with a 30-second busy timeout; no surfaced exceptions and expected total trial counts, but swallowed internal warnings or latency hidden inside calls are not ruled out. Throughput falls with threads, consistent with GIL, SQLite serialization and CPU contention; this test cannot assign the cause to WAL. Independent process throughput and lock-wait instrumentation were not measured.

## 4. Cost accounting

**ASSUMED** prices: $2 per million input tokens, $8 per million output tokens. These are parameters, not real provider prices. The actual mock run consumes one 500-in/100-out call and yields five trials: $0.0018/run, $0.36/1,000 trials and $0.0018 per accepted run at the observed 30/30 agent-quality acceptance in this fixture. A zero acceptance rate makes observed dollars per accepted candidate undefined. The extrapolations assume one call and five evaluated trials per iteration with no retries, fixed token counts and fixed acceptance; they exclude infrastructure cost.

| Iterations | Input/output tokens per call | Tokens/run | $/run | $/1k trials | $/accepted at 25% |
|---:|---:|---:|---:|---:|---:|
| 1 | 500/100 | 600 | 0.0018 | 0.36 | 0.0072 |
| 1 | 4,000/800 | 4,800 | 0.0144 | 2.88 | 0.0576 |
| 5 | 500/100 | 3,000 | 0.0090 | 0.36 | 0.0360 |
| 5 | 4,000/800 | 24,000 | 0.0720 | 2.88 | 0.2880 |
| 20 | 500/100 | 12,000 | 0.0360 | 0.36 | 0.1440 |
| 20 | 4,000/800 | 96,000 | 0.2880 | 2.88 | 1.1520 |

History is measured using the actual formatter and folding implementation. Token estimate below is characters/4, not a tokenizer; apply only as extra input tokens when not already included in the assumed per-call count. `recent` actually formats the last 10 attempts, whereas `folding` retains every digest and selected expansions.

| Attempts | recent chars | folding chars | estimated extra $/call recent / folding |
|---:|---:|---:|---:|
| 1 | 130 | 418 | $0.000065 / $0.000209 |
| 10 | 689 | 1,789 | $0.000345 / $0.000895 |
| 25 | 698 | 2,886 | $0.000349 / $0.001443 |
| 50 | 698 | 4,711 | $0.000349 / $0.002355 |
| 100 | 709 | error: exceeds 6,000-char budget | $0.000354 / undefined |

Folding exceeds its 6,000-character budget for the 100-attempt fixture and raises `ValueError`; this is documented fail-closed behavior, not silently truncated history. It is not safe to extrapolate a price after the exception. For a continuing run, total prompt cost is the sum across iterations, not the final history length multiplied blindly by every iteration. Input/output counts here are assigned mock accounting values; no real tokenizer or provider usage was observed.

## 5. Backtest evaluator

`evaluate_window` only, seeded OHLCV, momentum fast window 5, 10 warmed repetitions per cell. Throughput is the reciprocal of median single-config time; it excludes the full agent runner, persistence and bootstrap work. Common warmup uses a one-config grid in this microbenchmark. Real multi-config grid warmup uses the longest config across the grid.

| Bars | slow=20 whole configs/s | slow=20 common configs/s | slow=200 whole configs/s | slow=200 common configs/s | common warmup bars (20 / 200) |
|---:|---:|---:|---:|---:|---:|
| 250 | 1047 | 1093 | 1053 | 1123 | 21 / 0 |
| 500 | 1487 | 1480 | 1531 | 1541 | 21 / 0 |
| 1,000 | 1469 | 1453 | 1503 | 1516 | 21 / 201 |
| 2,500 | 1452 | 1391 | 1469 | 1417 | 21 / 201 |
| 5,000 | 1264 | 1263 | 1288 | 1284 | 21 / 201 |

Individual medians and p95, including slow=100, are in the raw JSON. Whole versus common timings differ by only a few percent in many cells and are noisy; no reliable runtime penalty or speedup is established. At 250 and 500 bars a 201-bar warmup exceeds the 40% limit and the rule falls back to whole-window scoring. The rule changes the scoring sample and should be retained for comparability, not removed based on this timing. Measuring common warmup alone cannot show the cost of computing the grid or the full runner.

## Ranked engineering decisions

1. **Fix partial-OOS temporal visibility first.** Blank all future/undated OOS fields independently of Sharpe, test each field and partially populated rows. Expected gain: eliminate the demonstrated leak class; verify with a zero-leak rerun, including knowledge-time tests. This is correctness, not a performance estimate.
2. **Avoid rebuilding the evidence graph for every lookup.** Cache or incrementally maintain the projection with invalidation on writes and market/knowledge cutoffs; bound retained memory and keep temporal tests. Evidence: 50k graph median 2.53 s, traced peak 258 MB. A cache could avoid much of that rebuild on repeated unchanged queries, but speedup and resident-memory tradeoffs are unmeasured; benchmark cold, warm and invalidation paths.
3. **Make record_trials transactional in bounded chunks.** The 100-row prototype is 24.4x faster in this fixture; atomic failure semantics and lock duration change, so choose bounded batch size and test rollback and concurrent writers before adoption. This is a measured prototype gain, not a claim about production throughput.
4. **Bound reads and defer sidecars to useful requests.** Full visible rows cost 540 ms at 50k, and current graph search pays for the whole projection even at k=10. Push scope and relevant predicates into SQL, paginate or materialize summaries, and measure correctness under cutoff. Limit optional sidecar calls when latency matters; the 0 ms mock sidecar added about 5 ms with this tiny growing store, likely more at larger graph sizes. Exact improvement from indexing is unmeasured.
5. **Prefer process-based parallelism only after measuring it.** Threads fell from about 31 to 24 runs/s at four concurrent runs, with expected stored trial counts and no surfaced errors. Investigate CPU/GIL versus lock wait with profiles and a process comparison; do not claim SQLite contention is proven. Expected gain unknown.
6. **Set a history policy and budget explicitly.** Recent mode bounds prompt history to ten attempts; folding stores every digest and fails at this fixture’s 100 attempts. At 50 attempts the approximate extra input cost is $0.00236/call for folded versus $0.00035 recent under assumed prices. Bound or summarize digests if completeness can be relaxed, or fail visibly and size the budget if it cannot; verify quality impact before changing defaults.

## Reproduce

From the artifacts root, run each script in a separate process. All results are overwritten. `bench_memory.py` deliberately reaches 50k rows and is the longest; do not run several simultaneously if clean latency numbers matter. The original measurements were taken with some overlap, as noted above.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/aggar/AgentQuant
for area in memory memory_write accuracy agent cost backtest; do
  /Users/aggar/AgentQuant/.venv/bin/python "engineering/bench_${area}.py"
done
/Users/aggar/AgentQuant/.venv/bin/python engineering/repro_partial_oos_leak.py
```

`bench_agent.py --concurrency-only` refreshes only the concurrency section of the existing agent JSON. Raw JSON includes actual samples; scripts require the supplied environment and perform no installations. `engineering/build_readme.py` renders these tables from the raw files and contains the interpretation text.
