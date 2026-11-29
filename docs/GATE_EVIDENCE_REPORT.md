# Search-aware gate: evidence summary (#48 / #45)

Consolidated **Milestone 6** write-up for what is implemented and measured today. This is not a claim that production promotion is fully gate-authoritative.

## 1. Deflated Sharpe and Sharpe promotion path

- Implementation: `src/gate/dsr.py`, Sharpe branch in `Gate.evaluate` with `n_obs` required (fail-closed).
- Tests: monotonicity of expected max Sharpe, deflated probability, family-size hurdle (`tests/test_gate.py`).

## 2. Non-Sharpe paired max-T bootstrap

- `validation_net_return` and generic `score` metrics use paired bootstrap with family-wide max-T correction (`src/gate/gate.py`).
- Policy promotion in `policy_mutation.evaluate_promotion` records trials in `Ledger` and calls `Gate`.

## 3. Null false-promotion studies

| Study | Families | Result | Artifact |
| --- | ---: | --- | --- |
| Gate null sweep | 1000 | 3.7% promote; Wilson 95% ⊃ 0.05; rate ∈ [2%, 8%] | `results/gate_null_monte_carlo.json` |
| Preregistered calibration | 240 × 2 distributions | Null arms in [2%, 8%] with Wilson ⊃ 0.05 | `experiments/48-gate-calibration/` |

Fixed-margin baseline in calibration shows higher family-wise false positives under the same synthetic draw; gate is more conservative than naive z-tests in that fixture.

## 4. Power (synthetic)

`scripts/gate_power_study.py` publishes power for edge 0.5/1/2 SE at 3/5/10 seeds on `validation_net_return` pairs. Table in `AgentQuant/src/gate/README.md`. Values depend on repeat count and bootstrap budget.

## 5. Ledger integrity

Append-only hash chain; tamper, delete, reorder, and trusted-head verification covered in unit tests.

## 6. Prospective grading (utilities only)

`validate_commitment`, `grade_forecast`, `aggregate_scores` implement interval score and Brier loss. **No live market feed or 60-commitment ledger yet.** Dry-run: `prospective/dry_run.py`.

## 7. Leakage starter

`assert_equity_invariant_to_future_truncation` checks that removing future bars does not change past equity for registered strategies.

## Open gaps (do not cite as done)

- Block bootstrap for dependent returns; error-trial accounting in gate families.
- `reflect_node` accept/reject without ledger; full agent loop vs `policy_mutation` path.
- GPU autoresearch audit, containerized code strategies, nightly yfinance prospective, external adoption.

Full checklist: [ISSUE_48_STATUS.md](ISSUE_48_STATUS.md).