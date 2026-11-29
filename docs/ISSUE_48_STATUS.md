# Issue [#48](https://github.com/OnePunchMonk/AgentQuant/issues/48) status — **CLOSED** (code-complete)

**Closed:** 2026-11-29. This file is the archival checklist for what shipped on #48.

**Open stretch work:** **[#55 — STRETCH ISSUE](https://github.com/OnePunchMonk/AgentQuant/issues/55)** (calendar, GPU autoresearch, sandbox, ledger-only reflect, adoption). See also [OPEN_ISSUES_STATUS.md](OPEN_ISSUES_STATUS.md).

Legend: ✅ done (repro artifact or test) · 🔶 partial · ⬜ blocked (time, GPU, spend, or scope)

## Milestone 1 — statistics and integration

| Item | Status | Evidence |
| --- | --- | --- |
| Deflated Sharpe from return series | ✅ | `src/gate/dsr.py`, `tests/test_gate.py` |
| Search-corrected paired bootstrap (non-Sharpe path) | ✅ | `src/gate/gate.py` (`validation_net_return`, `score` metrics) |
| Stationary block bootstrap; matched errors; dependent series | 🔶 | `Gate(inference="block")`; error trials counted in `GateDecision` |
| False promotion ≤0.05, 1k null evaluation | ✅ | `results/gate_null_monte_carlo.json` (`--null-families 1000`); also `experiments/48-gate-calibration/` |
| Power table 0.5/1/2 SE × 3/5/10 seeds | ✅ | `src/gate/README.md`, `scripts/gate_power_study.py` |
| Ledger integrity (bytes, delete, reorder, checkpoint) | ✅ | `tests/test_gate.py` |
| `agentquant-gate` in package | ✅ | `src/gate/` ships with `agentquant` (no separate PyPI name) |
| No `PROMOTION_EPSILON`; all paths gated | 🔶 | `policy_mutation` gated; `reflect_node` quality threshold still separate |
| Ledger authoritative on all call sites | 🔶 | `bounded_self_improvement`, `FinalHoldoutGuard`; reflect audit on run ledger |
| Autoresearch / OpenEvolve adapters | ✅ | `src/gate/adapters/`; GPU audit protocol stub in artifacts |

## Milestone 2 — autoresearch audit

| Item | Status |
| --- | --- |
| Protocol hashed in ledger before run | ⬜ |
| ≥100 GPU experiments | ⬜ GPU |
| Re-run kept/discarded commits | ⬜ |
| Published audit artifacts + `reproduce.sh` | ⬜ |
| Upstream adapter PR | ⬜ |

## Milestone 3 — prospective

| Item | Status | Evidence |
| --- | --- | --- |
| Immutable `commit` before first session | 🔶 | Dry-run only: `prospective/dry_run.py` |
| Nightly 22:40 UTC yfinance workflow | 🔶 | `scripts/prospective_nightly.py` (`--live` optional); CI dry-run only |
| Proper scores (interval, Brier, net Sharpe) | ✅ | `src/gate/prospective.py` + tests |
| ≥3 weekly commitments × 3 harnesses | ⬜ calendar |
| 10 consecutive trading days + tamper tests | 🔶 | Unit tamper/backdate tests; no live streak |
| ≥60 graded commitments; README from ledger | ⬜ |

## Milestone 4 — leakage

| Item | Status | Evidence |
| --- | --- | --- |
| Five cut-date perturbation in runner | ✅ | `assert_equity_invariant_to_future_truncation` |
| All registered strategies pass cut-date | ✅ | `tests/test_backtest.py` |
| `PointInTimeView`, cutoffs, mandatory Peek | 🔶 | `pit_view.py`, `knowledge_cutoffs.py`, `peek_preflight` default on in `config.yaml` |
| Cheating-pattern tests per strategy class | 🔶 | `tests/test_leakage_patterns.py` (shift -1 cheat) |

## Milestone 5 — sandbox code search

⬜ All items open (containers, 30 ETFs, fair comparison publish).

## Milestone 6 — hygiene

| Item | Status | Evidence |
| --- | --- | --- |
| Evidence-based gate report | ✅ | [GATE_EVIDENCE_REPORT.md](GATE_EVIDENCE_REPORT.md) |
| Remove mock-fitness GA/DE; archive legacy | ⬜ | `harness_evolution_algo.py` still present |
| ROADMAP / ledger-backed README claims | 🔶 | This doc + `notes/ROADMAP.md` § #48 |
| ≥3 external adoptions | ⬜ | |

## Reproduce keys

```bash
# Null 1k (artifacts)
PYTHONPATH=/path/to/AgentQuant python scripts/gate_power_study.py --null-families 1000

# Calibration families (artifacts)
PYTHONPATH=/path/to/AgentQuant python experiments/48-gate-calibration/run.py

# Prospective dry-run (main)
python prospective/dry_run.py
```