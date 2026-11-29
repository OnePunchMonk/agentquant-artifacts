#!/usr/bin/env python3
"""Estimate gate power for Sharpe improvements (#48 milestone 1 table)."""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _simulate_trial(seed: int, edge_se: float, n_paired_seeds: int, n_obs: int, n_bootstrap: int):
    rng = random.Random(seed)
    baseline = 0.10
    edge = edge_se * 0.03  # Sharpe points above incumbent (synthetic, not market calibrated)
    candidate = baseline + edge
    incumbent_scores = [baseline + rng.gauss(0, 0.01) for _ in range(n_paired_seeds)]
    candidate_scores = [candidate + rng.gauss(0, 0.01) for _ in range(n_paired_seeds)]
    noise_trials = 6
    family = [incumbent_scores, candidate_scores]
    for _ in range(noise_trials):
        family.append([baseline + rng.gauss(0, 0.02) for _ in range(n_paired_seeds)])

    from src.gate import Gate, Ledger

    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "ledger.jsonl")
        names = ["incumbent", "candidate"] + [f"noise{i}" for i in range(noise_trials)]
        for name, scores in zip(names, family):
            with ledger.trial(config={"name": name}, family="sim", metric="validation_net_return", trial_id=name) as t:
                t.record(scores=scores)
        decision = Gate(ledger, family="sim", metric="validation_net_return", n_bootstrap=n_bootstrap).evaluate(
            "candidate",
            "incumbent",
            protected_candidate=candidate,
            protected_incumbent=baseline,
        )
        return decision.outcome == "promote"


def run_study(edges: tuple[float, ...], seed_counts: tuple[int, ...], *, n_bootstrap: int, repeats: int) -> dict:
    table: dict[str, dict[str, float]] = {}
    n_obs = 120
    for edge in edges:
        row: dict[str, float] = {}
        for n_seeds in seed_counts:
            hits = sum(
                _simulate_trial(
                    seed=10_000 * int(edge * 10) + n_seeds + rep,
                    edge_se=edge,
                    n_paired_seeds=n_seeds,
                    n_obs=n_obs,
                    n_bootstrap=n_bootstrap,
                )
                for rep in range(repeats)
            )
            row[str(n_seeds)] = hits / repeats
        table[str(edge)] = row
    return {
        "edges_standard_errors": list(edges),
        "seed_replicates_per_cell": list(seed_counts),
        "n_bootstrap": n_bootstrap,
        "simulation_repeats": repeats,
        "power": table,
        "command": "python scripts/gate_power_study.py",
    }


class _MemoryLedger:
    def __init__(self, records: list[dict]):
        self.records = records

    def entries(self):
        return self.records[:]

    def append(self, kind, **fields):
        self.records.append({"type": kind, **fields})


def _wilson(promotes: int, n: int) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    z = 1.959963984540054
    p = promotes / n
    denom = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [mid - half, mid + half]


def _null_family(
    rng: random.Random,
    *,
    n_candidates: int,
    n_obs: int,
    n_bootstrap: int,
) -> bool:
    from src.gate.gate import Gate

    scores = [[rng.gauss(0.0, 1.0) for _ in range(n_obs)] for _ in range(n_candidates)]
    selected = 1 + max(range(n_candidates - 1), key=lambda i: statistics.fmean(scores[i + 1]))
    records = [
        {
            "type": "trial",
            "trial_id": str(j),
            "family": "null",
            "metric": "score",
            "direction": "max",
            "scores": row,
        }
        for j, row in enumerate(scores)
    ]
    decision = Gate(
        _MemoryLedger(records),
        family="null",
        metric="score",
        n_bootstrap=n_bootstrap,
        random_seed=rng.randint(0, 2**31 - 1),
    ).evaluate(str(selected), "0", protected_candidate=0.0, protected_incumbent=0.0)
    return decision.outcome == "promote"


def run_null_study(
    *,
    n_families: int,
    n_candidates: int = 5,
    n_obs: int = 10,
    n_bootstrap: int = 999,
    seed: int = 48,
) -> dict:
    """Null-only search families (#48); ``n_families * n_candidates`` candidate slots."""
    rng = random.Random(seed)
    n_bootstrap = max(999, n_bootstrap)
    promotes = sum(
        _null_family(rng, n_candidates=n_candidates, n_obs=n_obs, n_bootstrap=n_bootstrap)
        for _ in range(n_families)
    )
    rate = promotes / n_families
    wilson = _wilson(promotes, n_families)
    return {
        "n_families": n_families,
        "n_candidates_per_family": n_candidates,
        "null_candidate_slots": n_families * n_candidates,
        "n_observations_per_trial": n_obs,
        "n_bootstrap": n_bootstrap,
        "false_promotion_count": promotes,
        "false_promotion_rate": rate,
        "wilson95": wilson,
        "wilson_contains_0_05": wilson[0] <= 0.05 <= wilson[1],
        "within_prd_tolerance_0_02_0_08": 0.02 <= rate <= 0.08,
        "note": "CPU-only; complements experiments/48-gate-calibration for issue #48.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bootstrap", type=int, default=1999, help="Bootstrap draws (min 999 for Gate).")
    parser.add_argument("--repeats", type=int, default=40)
    parser.add_argument("--null-families", type=int, default=0, help="If >0, run null false-promotion study only.")
    parser.add_argument("--null-candidates", type=int, default=5)
    parser.add_argument("--null-seed", type=int, default=48)
    parser.add_argument("--json-out", type=Path, default=ROOT / "results" / "gate_power_study.json")
    args = parser.parse_args()

    if args.null_families > 0:
        report = {
            "study": "null_false_promotion",
            "null": run_null_study(
                n_families=args.null_families,
                n_candidates=args.null_candidates,
                n_bootstrap=max(999, args.bootstrap),
                seed=args.null_seed,
            ),
            "command": "python scripts/gate_power_study.py "
            f"--null-families {args.null_families} --null-candidates {args.null_candidates}",
        }
        out = ROOT / "results" / "gate_null_monte_carlo.json"
    else:
        report = run_study(
            (0.5, 1.0, 2.0),
            (3, 5, 10),
            n_bootstrap=max(999, args.bootstrap),
            repeats=args.repeats,
        )
        out = args.json_out

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
