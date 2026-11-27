# Offline demo: one research decision

> **Synthetic demo, not historical performance.** The input is locally generated synthetic price data; no credentials or external market data were used. This is an onboarding example, not evidence of a profitable trading strategy or of improved search-policy performance.

## Decision

**Search question:** among the momentum fast/slow window pairs tried on the synthetic `DEMO` series, which candidate passes the in-sample quality threshold, and what happens on the reserved holdout?

Five grid-search candidates were attempted. The best in-sample candidate was `fast_window=20, slow_window=100` (Sharpe **1.139**), so the reflect step accepted it at the in-sample quality gate. Its holdout Sharpe was **-0.918** and holdout return was **-9.3%**. The holdout evaluator records these metrics; it does not veto the candidate or change the run status. The manifest still reports `passed_quality_gate`. This is a negative holdout signal, not an enforced rejection or promotion decision.

## Candidates

| Fast window | Slow window | In-sample Sharpe |
|---:|---:|---:|
| 20 | 100 | 1.139 |
| 17 | 91 | 1.017 |
| 50 | 150 | 0.838 |
| 63 | 252 | 0.507 |
| 50 | 200 | 0.190 |

The holdout is reserved by the run (`time_boundary`: `2026-03-23 00:00:00`); search used only earlier synthetic data. The holdout value is a diagnostic for this one run, not a generalization claim.

## Reproduce

To rerun the workflow from the captured source revision, clone AgentQuant, check out commit `dddf2a88e2b739e9599d8984bf2c15baf26f1c78`, create and activate a virtual environment, and install the base package. For example: `git clone https://github.com/OnePunchMonk/AgentQuant.git && cd AgentQuant && git checkout dddf2a88e2b739e9599d8984bf2c15baf26f1c78`; then `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -e . && AGENTQUANT_RUNS_DIR="$(mktemp -d)" python -m src.demo`. The demo writes `results/demo_run.json` relative to the checkout and needs no API keys or external market data. This regenerates a new run with a new ID and current synthetic date range, not a byte-identical copy. The captured raw output is [`demo_run.json`](demo_run.json), and its manifest with all tried candidates is [`demo_run.manifest.json`](demo_run.manifest.json).

To regenerate this Markdown from the checked-in artifacts, run `python render_demo_report.py` from this directory. The recorded run ID is `eccf7402c251`.
