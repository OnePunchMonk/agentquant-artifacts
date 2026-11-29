# Scripts (agentquant-artifacts)

Runnable entrypoints for benchmarks, memo export, and verification. **Not** part of the pip package.

## Prerequisite

Install AgentQuant from the sibling repo (or PyPI when published):

```bash
pip install -e /path/to/AgentQuant
```

Scripts import `src.*` from that install. This repo’s root is **not** added to `PYTHONPATH`.

## Layout

| Script | Purpose |
| --- | --- |
| `export_research_memo.py` | Wrapper for `agentquant export-memo` (install package first) |
| `oos_headline_benchmark.py` | Fixture sealed-holdout arms table (#42) |
| `benchmark_hypothesis_techniques.py` | Offline hypothesis-generator comparison (#24) |
| `gate_power_study.py` | Gate power table (#48) |
| `verify_research_tool_urls.py` | Literature URL fixture / `--live` checks (#22) |

Heavier harness-evolution and fair-search runners remain under `benchmarks/`.