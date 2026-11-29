# Autoresearch audit protocol (#48 M2) — not executed

**Status:** preregistered stub. Requires GPU budget, ≥100 unmodified autoresearch runs, and owner approval.

## Before any run

1. Hash this file into the trial `Ledger` (`commit` entry with SHA-256 of this document).
2. Pin autoresearch commit and AgentQuant `code_hash`.
3. Record `MAX_GPU_HOURS` and stop conditions.

## Planned workflow (from issue #48)

1. Run unmodified autoresearch for ≥100 experiments on GPU; import all trials.
2. Re-run each kept commit and parent; random sample 20 discarded commits + parents × 5 seeds.
3. Gate every promotion decision; publish retain/reject fractions, seed variance, negative results.
4. Ship `reproduce.sh`, raw JSONL ledger, and per-commit outcomes under `experiments/autoresearch_audit/results/`.
5. Offer adapter upstream via issue or PR.

## Blockers

- No GPU runner checked in.
- No trial import path from autoresearch logs.
- Do **not** check off issue #48 M2 until artifacts exist on disk.

When unblocked, open a child issue and link here.