"""Render an auditable Markdown comparison from historical benchmark JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean, median


DEFAULT_INPUT = Path(__file__).resolve().parents[1] / "results/hypothesis_techniques_spy.json"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "docs/HYPOTHESIS_AGENT_COMPARISON.md"


def comparison_markdown(data: dict) -> str:
    """Summarize recorded per-regime candidate-average holdout Sharpes."""
    if data.get("benchmark") != "hypothesis_techniques_public_historical_v2":
        raise ValueError("input is not the supported public historical benchmark")
    records = data.get("results")
    if not isinstance(records, list) or not records:
        raise ValueError("benchmark has no regime results")

    methods = sorted({method for row in records for method in row.get("metrics", {})})
    if not methods:
        raise ValueError("benchmark has no method metrics")

    scores = {}
    for row in records:
        regime = row["regime"]
        for method in methods:
            metric = row.get("metrics", {}).get(method)
            value = metric.get("holdout_mean_sharpe") if metric else None
            if value is None:
                continue
            if not isinstance(value, (int, float)):
                raise ValueError(f"invalid Sharpe for {regime}/{method}")
            scores.setdefault(method, []).append((regime, float(value)))

    lines = [
        "# Historical Hypothesis Technique Comparison",
        "",
        "This report is generated from the checked-in historical benchmark JSON. It reports each technique's **mean candidate holdout Sharpe within a regime**; it does not establish prospective performance or a statistically reliable winner.",
        "",
        f"- Benchmark: `{data['benchmark']}`; symbol: `{data.get('symbol', 'unspecified')}`.",
        f"- Regimes: {len(records)}; candidate budget: {data.get('candidate_budget', 'unspecified')}.",
        f"- Price source: {data.get('provenance', {}).get('provider', 'unspecified')}; SHA-256: `{data.get('provenance', {}).get('price_sha256', 'not recorded')}`.",
        f"- Cost model: {data.get('transaction_cost_model', 'not recorded')}; per-turnover cost: {data.get('results', [{}])[0].get('metrics', {}).get(methods[0], {}).get('cost_bps_per_unit_turnover', 'not recorded')} bps.",
        "- Each window uses a chronological 60/40 train/holdout split. Method rankings below use only holdout values.",
        "",
        "## Per-regime comparison",
        "",
        "Higher values rank first within that regime. Candidate counts vary by technique, so these are not equal sample-size comparisons.",
        "",
        "| Regime | Full regime window | Train through | Train rows | Holdout rows | Technique | Candidate count | Mean candidate holdout Sharpe |",
        "|---|---|---:|---:|---:|---|---:|---:|",
    ]
    for row in records:
        available = []
        for method in methods:
            metric = row.get("metrics", {}).get(method)
            if metric and metric.get("holdout_mean_sharpe") is not None:
                available.append((method, float(metric["holdout_mean_sharpe"]), metric.get("candidate_count", 0)))
        if not available:
            continue
        best = max(value for _, value, _ in available)
        leaders = {method for method, value, _ in available if abs(value - best) <= 1e-6}
        for method, value, count in sorted(available, key=lambda item: (-item[1], item[0])):
            marker = " (top; tied)" if len(leaders) > 1 and method in leaders else " (top)" if method in leaders else ""
            lines.append(
                f"| {row['regime']} | {row['date_start']}–{row['date_end']} | {row.get('split_date', '—')} | {row.get('train_observations', '—')} | {row.get('holdout_observations', '—')} | {method}{marker} | {count} | {value:.6f} |"
            )

    lines.extend(["", "## Across-regime summary", "",
                  "The aggregate is an unweighted average of the regime-level means above; it is not pooled across daily returns. `Top` counts exact-within-rounding ties (1e-6 tolerance).", "",
                  "| Technique | Regimes with results | Macro mean Sharpe | Median regime Sharpe | Top regimes |", "|---|---:|---:|---:|---:|"])
    wins = {method: 0 for method in methods}
    for row in records:
        vals = [(method, row.get("metrics", {}).get(method, {}).get("holdout_mean_sharpe")) for method in methods]
        vals = [(method, float(value)) for method, value in vals if value is not None]
        if vals:
            best = max(value for _, value in vals)
            for method, value in vals:
                if abs(value - best) <= 1e-6:
                    wins[method] += 1
    for method in methods:
        values = [value for _, value in scores.get(method, [])]
        if values:
            lines.append(f"| {method} | {len(values)} | {mean(values):.6f} | {median(values):.6f} | {wins[method]} |")
        else:
            lines.append(f"| {method} | 0 | — | — | 0 |")

    lines.extend(["", "## Limits", "",
                  "These descriptive results use one public symbol, fixed historical windows, a static parameter catalog, and overlapping proposals. A technique's higher score in this table is not evidence that its generator caused the score difference. Candidate-level dependence and repeated strategy variants are not adjusted for; no confidence intervals or significance tests are reported. The literature arm is based on the repository's dated summary corpus, and HyDE is a deterministic template generator in this benchmark.", "",
                  f"Source: [`hypothesis_techniques_spy.json`](../results/hypothesis_techniques_spy.json).", ""])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    report = comparison_markdown(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
