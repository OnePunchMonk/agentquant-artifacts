#!/usr/bin/env python3
"""Audit the committed offline #31 run artifact without rerunning the agent.

This checks data completeness and the preregistered conclusions. It cannot
verify live backend prompt consumption; the offline path intentionally has no
LLM calls and is only a wiring/measurement check.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTIFACT = HERE.parents[1] / "results" / "31-offline-mutation.json"
RUN_LOG = HERE.parents[1] / "results" / "31-offline-mutation-run.log"
EXPECTED_SEEDS = [7, 11, 19, 23, 29, 31, 37, 41]
EXPECTED_DATA_SEEDS = [4101, 9103]
EXPECTED_MODES = {"evidence_conditioned", "random"}


def main() -> None:
    report = json.loads(ARTIFACT.read_text())
    assert report["seeds"] == EXPECTED_SEEDS
    assert report["data_seeds"] == EXPECTED_DATA_SEEDS
    assert report["budget"]["llm_calls"] == 0
    assert report["budget"]["mutations_per_arm_episode"] == 1
    assert report["budget"]["iterations_max"] == 1

    rows = report["rows"]
    episode_ids = {
        int(data_seed): [episode["episode_id"] for episode in episodes]
        for data_seed, episodes in report["episodes"].items()
    }
    assert set(episode_ids) == set(EXPECTED_DATA_SEEDS)
    assert all(len(ids) == 6 and len(set(ids)) == 6 for ids in episode_ids.values())
    expected = {
        (data_seed, seed, episode_id, mode)
        for data_seed, ids in episode_ids.items()
        for seed in EXPECTED_SEEDS
        for episode_id in ids
        for mode in EXPECTED_MODES
    }
    expected_cells = len(expected)
    assert len(rows) == expected_cells, (len(rows), expected_cells)
    seen: set[tuple[int, int, str, str]] = set()
    for row in rows:
        key = (row["data_seed"], row["seed"], row["episode_id"], row["mode"])
        assert key not in seen, f"duplicate cell: {key}"
        seen.add(key)
        assert row["status"] == "ok", (key, row.get("status"))
        assert row["mode"] in EXPECTED_MODES
        assert row["mutation"], f"missing mutation record: {key}"
        assert row["mutation"]["patch"]["prompt_template"] == row["child_prompt_template"]
    assert seen == expected, ("missing or unexpected cells", expected - seen, seen - expected)

    calculated = {}
    for data_seed in EXPECTED_DATA_SEEDS:
        by_cell = {
            (row["seed"], row["episode_id"], row["mode"]): row
            for row in rows if row["data_seed"] == data_seed
        }
        deltas = []
        for seed in EXPECTED_SEEDS:
            per_seed = []
            for episode_id in episode_ids[data_seed]:
                conditioned = by_cell[(seed, episode_id, "evidence_conditioned")]
                random_control = by_cell[(seed, episode_id, "random")]
                per_seed.append(conditioned["holdout_net_return"] - random_control["holdout_net_return"])
            deltas.append(sum(per_seed) / len(per_seed))
        calculated[data_seed] = deltas
        signs = {
            "positive": sum(delta > 0 for delta in deltas),
            "zero": sum(delta == 0 for delta in deltas),
            "negative": sum(delta < 0 for delta in deltas),
        }
        summary = report["summaries"][str(data_seed)]
        assert summary["status"] == "complete" and len(summary["per_seed_differences"]) == len(deltas)
        assert all(abs(a - b) < 1e-12 for a, b in zip(summary["per_seed_differences"], deltas))
        assert signs == {key: summary[key] for key in signs}
        mean_delta = sum(deltas) / len(deltas)
        assert abs(summary["difference_mean"] - mean_delta) < 1e-12
        if all(delta == 0 for delta in deltas):
            assert summary["ci95"] == [0.0, 0.0]
    assert report["stable"] is False

    log_text = RUN_LOG.read_text(errors="replace")
    warmup_failures = log_text.count("Holdout evaluation failed:")
    assert warmup_failures > 0, "expected internal holdout-evaluation failures are not documented in the run log"
    print(f"PASS: {len(rows)} cells match the full expected Cartesian grid; paired seed deltas recomputed from rows")
    for data_seed, deltas in calculated.items():
        mean_delta = sum(deltas) / len(deltas)
        print(f"RESULT: data_seed={data_seed}, mean paired seed delta={mean_delta:.12g}, "
              f"positive/zero/negative={sum(d > 0 for d in deltas)}/"
              f"{sum(d == 0 for d in deltas)}/{sum(d < 0 for d in deltas)}")
    print(f"CAVEAT: run log records {warmup_failures} internal holdout-evaluation failures; inspect before interpreting outer scores")
    print("LIMIT: offline fallback made zero LLM calls; this artifact does not establish live prompt consumption")


if __name__ == "__main__":
    main()
