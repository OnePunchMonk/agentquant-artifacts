"""Offline, fixed-protocol retrieval comparison. No network or credentials."""
from __future__ import annotations

import json
import random
import statistics
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from src.agent.generators.provider_hyde import ProviderHydeGenerator
from src.agent.hyde_retrieval import Evidence, HydeRetrievalTool, HypothesisRequest, LexicalSimilarity
from src.agent.parameter_grid import ParameterGrid

SEEDS = (7, 11, 19, 23, 29, 31, 37, 41)
# The stub expansions and labels are handcrafted for this controlled fixture.
DATASETS = {
    "A": [
        ("bull expansion", "trend following rising prices momentum", "trend following rising prices momentum long signal"),
        ("bear selloff", "downside falling prices defensive momentum", "downside falling prices defensive momentum short signal"),
        ("crisis turbulence", "volatility shock risk reduction protective", "volatility shock risk reduction protective exposure"),
        ("sideways consolidation", "range oscillation reversal mean reversion", "range oscillation reversal mean reversion signal"),
    ],
    "B": [
        ("growth advance", "persistent drift breakout strength", "persistent drift breakout strength continuation"),
        ("decline contraction", "negative drift weakness hedging", "negative drift weakness hedging exposure"),
        ("stress upheaval", "dispersion spikes deleveraging instability", "dispersion spikes deleveraging instability defensive"),
        ("stagnant corridor", "bounded swings oscillatory correction", "bounded swings oscillatory correction contrarian"),
    ],
}


class StubCompletions:
    def __init__(self, expansions):
        self.expansions = expansions
        self.calls = 0

    def create(self, **kwargs):
        self.calls += 1
        prompt = json.loads(kwargs["messages"][1]["content"])
        row = {"description": self.expansions[prompt["regime"]], "strategy_type": "momentum",
               "proposed_params": prompt["parameter_grids"]["momentum"][0]}
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps([row])))])


def run():
    rows = []
    score = LexicalSimilarity()
    for dataset, items in DATASETS.items():
        for seed in SEEDS:
            rng = random.Random(seed)
            client = StubCompletions({query: expansion for query, expansion, _ in items})
            provider = ProviderHydeGenerator(client=SimpleNamespace(chat=SimpleNamespace(completions=client)),
                                             model="offline-handcrafted-stub")
            for index, (query, expansion, relevant) in enumerate(items):
                evidence = [Evidence(f"target-{index}", relevant, "fixture", "2020-01-01", "2020-01-01",
                                     "momentum", quality=1.0, evidence_tier="fixture")]
                other = [j for j in range(len(items)) if j != index]
                rng.shuffle(other)
                for j in other:
                    # Distractors combine the user's query with unrelated evidence,
                    # representing superficial keyword overlap rather than relevance.
                    evidence.append(Evidence(f"distractor-{j}", f"{query} {items[j][2]}", "fixture",
                                             "2020-01-01", "2020-01-01", "momentum", quality=0.0,
                                             evidence_tier="fixture"))
                rng.shuffle(evidence)
                req = HypothesisRequest(query, ("momentum",), "2021-01-01", max_hypotheses=1, max_evidence=1)
                start = time.perf_counter()
                candidates = HydeRetrievalTool(provider, evidence).run(req)
                hyde_time = time.perf_counter() - start
                hyde_id = candidates[0].citations[0] if candidates and candidates[0].citations else None
                start = time.perf_counter()
                ranked = sorted(((score(query, e.text), e.evidence_id) for e in evidence), key=lambda x: (-x[0], x[1]))
                plain_id = ranked[0][1] if ranked and ranked[0][0] > 0 else None
                plain_time = time.perf_counter() - start
                rows.append({"dataset": dataset, "seed": seed, "regime": query, "target": f"target-{index}",
                             "hyde_top": hyde_id, "plain_top": plain_id, "hyde_hit": int(hyde_id == f"target-{index}"),
                             "plain_hit": int(plain_id == f"target-{index}"), "hyde_seconds": hyde_time,
                             "plain_seconds": plain_time})
            assert client.calls == len(items)
    summaries = {}
    rng = np.random.default_rng(20261129)
    for dataset in DATASETS:
        deltas = [statistics.mean(r["hyde_hit"] - r["plain_hit"] for r in rows
                                  if r["dataset"] == dataset and r["seed"] == seed) for seed in SEEDS]
        samples = rng.choice(deltas, (10000, len(SEEDS)), replace=True).mean(axis=1)
        ci = [float(x) for x in np.quantile(samples, [0.025, 0.975])]
        sign = 1 if sum(d > 0 for d in deltas) >= 7 and ci[0] > 0 else -1 if sum(d < 0 for d in deltas) >= 7 and ci[1] < 0 else 0
        subset = [r for r in rows if r["dataset"] == dataset]
        summaries[dataset] = {"deltas": deltas, "mean_delta": statistics.mean(deltas), "bootstrap_95_ci": ci,
                              "positive": sum(d > 0 for d in deltas), "negative": sum(d < 0 for d in deltas),
                              "zero": sum(d == 0 for d in deltas), "rule_sign": sign,
                              "hyde_hit_rate": statistics.mean(r["hyde_hit"] for r in subset),
                              "plain_hit_rate": statistics.mean(r["plain_hit"] for r in subset),
                              "stub_calls": len(subset), "api_calls": 0, "api_cost_usd": 0}
    a, b = summaries["A"]["rule_sign"], summaries["B"]["rule_sign"]
    decision = "investigate_positive_fixture" if a == b == 1 else "negative_fixture" if a == b == -1 else "inconclusive"
    output = {"evidence_tier": "synthetic_fixture", "source_revision": "b5fabd5", "seeds": SEEDS,
              "decision": decision, "summaries": summaries, "rows": rows,
              "limitations": ["Handcrafted stub expansion and labels; no real model or trading outcomes.",
                              "Seeds share fixed templates; bootstrap is descriptive and not evidence of generalization.",
                              "Fixture intentionally introduces distractor keyword overlap; outcomes are design-dependent."]}
    Path(__file__).with_name("results.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"decision": decision, "summaries": summaries}, indent=2))


if __name__ == "__main__":
    run()
