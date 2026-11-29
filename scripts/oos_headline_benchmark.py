#!/usr/bin/env python3
"""Matched-arm sealed-holdout benchmark for README headline evidence (#42).

Uses synthetic episode splits (no network, no API keys). Publishes mean
holdout net return per arm across chronological episodes and seeds.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_SEEDS = (1, 2, 3, 4, 5)


def _episodes(ohlcv_seed: int, n_episodes: int = 4):
    from src.agent.episode_splits import DEFAULT_COST_BPS, build_episodes, synthetic_ohlcv

    ohlcv = synthetic_ohlcv(ohlcv_seed)
    return ohlcv, build_episodes(ohlcv, "SIM", n_episodes=n_episodes), DEFAULT_COST_BPS


def _run_arms(ohlcv, episodes, cost_bps: float, seeds: tuple[int, ...]) -> list[dict]:
    from src.agent.harness_config import harness_v1_base
    from src.agent.search_arms import (
        derive_structured_failure,
        run_fixed_arm,
        run_frozen_agent_arm,
        run_grid_search_arm,
        run_mutation_agent_arm,
        run_random_search_arm,
    )

    rows: list[dict] = []
    runners: dict[str, Callable] = {
        "fixed": lambda ep, seed: run_fixed_arm(ohlcv, ep, seed, cost_bps),
        "random_search": lambda ep, seed: run_random_search_arm(ohlcv, ep, seed, cost_bps),
        "grid_search": lambda ep, seed: run_grid_search_arm(ohlcv, ep, seed, cost_bps),
        "frozen_agent": lambda ep, seed: run_frozen_agent_arm(ohlcv, ep, seed, cost_bps, max_iterations=2),
    }

    for arm in runners:
        for seed in seeds:
            for ep in episodes:
                result = runners[arm](ep, seed)
                rows.append({
                    "arm": arm,
                    "seed": seed,
                    "episode_id": ep.episode_id,
                    "holdout_net_return": result.holdout_net_return,
                    "status": result.status,
                    "n_candidates": len(result.candidates),
                    "tool_calls": result.tool_calls,
                    "wall_time_s": result.wall_time_s,
                })

    for seed in seeds:
        incumbent = harness_v1_base()
        prior = None
        for ep in episodes:
            result, _, child = run_mutation_agent_arm(
                ohlcv, ep, seed, cost_bps, incumbent, prior, "evidence_conditioned",
                max_iterations=2,
            )
            rows.append({
                "arm": "mutation_evidence",
                "seed": seed,
                "episode_id": ep.episode_id,
                "holdout_net_return": result.holdout_net_return,
                "status": result.status,
                "n_candidates": len(result.candidates),
                "tool_calls": result.tool_calls,
                "wall_time_s": result.wall_time_s,
            })
            prior, incumbent = result, child

    for seed in seeds:
        incumbent = harness_v1_base()
        prior = None
        for ep in episodes:
            _ = derive_structured_failure(prior)
            result, _, child = run_mutation_agent_arm(
                ohlcv, ep, seed, cost_bps, incumbent, prior, "random",
                max_iterations=2,
            )
            rows.append({
                "arm": "mutation_random",
                "seed": seed,
                "episode_id": ep.episode_id,
                "holdout_net_return": result.holdout_net_return,
                "status": result.status,
                "n_candidates": len(result.candidates),
                "tool_calls": result.tool_calls,
                "wall_time_s": result.wall_time_s,
            })
            prior, incumbent = result, child

    return rows


def _summarize(rows: list[dict]) -> dict:
    by_arm: dict[str, list[float]] = defaultdict(list)
    costs: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        if row["status"] != "ok":
            continue
        try:
            by_arm[row["arm"]].append(float(row["holdout_net_return"]))
        except (TypeError, ValueError):
            continue
        costs[row["arm"]].append(float(row["wall_time_s"]))
    summary = {}
    for arm, values in by_arm.items():
        summary[arm] = {
            "n_graded": len(values),
            "mean_holdout_net_return": statistics.fmean(values) if values else None,
            "stdev_holdout_net_return": statistics.pstdev(values) if len(values) > 1 else 0.0,
            "mean_wall_time_s": statistics.fmean(costs[arm]) if costs.get(arm) else None,
        }
    return summary


def _render_svg(summary: dict) -> str:
    arms = sorted(summary.keys())
    values = [float(summary[a]["mean_holdout_net_return"] or 0.0) for a in arms]
    width, height = 720, 320
    margin_l, margin_b = 120, 48
    plot_w = width - margin_l - 24
    plot_h = height - margin_b - 24
    vmin = min(values + [0.0])
    vmax = max(values + [0.0])
    span = vmax - vmin or 1.0
    bar_w = max(18, plot_w // max(len(arms), 1) - 12)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
        '<text x="360" y="24" text-anchor="middle" font-family="system-ui,sans-serif" '
        'font-size="14" fill="#0f172a">Mean sealed holdout net return by arm (fixture)</text>',
    ]
    zero_y = 24 + plot_h - int(((0.0 - vmin) / span) * plot_h)
    parts.append(
        f'<line x1="{margin_l}" y1="{zero_y}" x2="{width - 24}" y2="{zero_y}" '
        'stroke="#94a3b8" stroke-width="1"/>'
    )
    for i, (arm, val) in enumerate(zip(arms, values)):
        x = margin_l + i * (plot_w // len(arms)) + 8
        bar_h = int(abs(val) / span * plot_h)
        base_y = zero_y
        if val >= 0:
            y = base_y - bar_h
            fill = "#0ea5e9"
        else:
            y = base_y
            fill = "#f97316"
        parts.append(f'<rect x="{x}" y="{y}" width="{bar_w}" height="{max(bar_h, 1)}" fill="{fill}"/>')
        parts.append(
            f'<text x="{x + bar_w // 2}" y="{height - 16}" text-anchor="middle" '
            f'font-family="system-ui,sans-serif" font-size="10" fill="#334155">{arm}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def _render_md(report: dict, *, svg_rel: str | None) -> str:
    seeds = ", ".join(str(s) for s in report["seeds"])
    lines = [
        "# Out-of-sample headline benchmark (fixture)",
        "",
        "Synthetic chronological episodes with sealed holdout grading. "
        "Arms share proposal/backtest budgets via the existing `search_arms` implementations "
        "(offline `FallbackPlanner`, zero API cost). Tracks [AgentQuant #42](https://github.com/OnePunchMonk/AgentQuant/issues/42).",
        "",
        f"Reproduce: `{report['command']}` (requires `pip install -e` AgentQuant). "
        f"Evidence tier: `{report['evidence_tier']}`. Raw rows: [results/oos_headline_benchmark.json](../results/oos_headline_benchmark.json).",
        "",
        "## Run configuration",
        "",
        "| Setting | Value |",
        "| --- | --- |",
        f"| Seeds | {seeds} |",
        f"| Episodes per seed | {report['n_episodes']} |",
        f"| OHLCV seed | {report['ohlcv_seed']} |",
        f"| Transaction cost (bps) | {report['cost_bps']} |",
        f"| Model API cost (USD) | {report['api_cost_usd']:.2f} |",
        f"| Graded cells per arm | {report['n_episodes']} × {len(report['seeds'])} = "
        f"{report['n_episodes'] * len(report['seeds'])} |",
        "",
    ]
    if svg_rel:
        lines += [
            f"![Mean holdout return by arm]({svg_rel})",
            "",
        ]
    lines += [
        "## Results",
        "",
        "| Arm | Graded cells | Mean holdout net return | Stdev | Mean wall time (s) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for arm in sorted(report["summary"].keys()):
        s = report["summary"][arm]
        lines.append(
            f"| {arm} | {s['n_graded']} | {s['mean_holdout_net_return']} "
            f"| {s['stdev_holdout_net_return']} | {s['mean_wall_time_s']} |"
        )
    lines += [
        "",
        "Interpretation: this table is a **wiring and fairness check**, not evidence that "
        "adaptive search beats frozen controls on real markets. A credible tie here is expected "
        "offline because the `FallbackPlanner` ignores prompt mutations ([#31](https://github.com/OnePunchMonk/AgentQuant/issues/31)). "
        "A historical walk-forward run with a live proposal model is preregistered in "
        "[HISTORICAL_OOS_HEADLINE.md](HISTORICAL_OOS_HEADLINE.md) and is not part of this fixture.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ohlcv-seed", type=int, default=7)
    parser.add_argument("--seeds", type=int, nargs="*", default=list(DEFAULT_SEEDS))
    parser.add_argument("--episodes", type=int, default=4)
    parser.add_argument("--json-out", type=Path, default=ROOT / "results" / "oos_headline_benchmark.json")
    parser.add_argument("--md-out", type=Path, default=ROOT / "docs" / "OUT_OF_SAMPLE_HEADLINE.md")
    parser.add_argument(
        "--svg-out",
        type=Path,
        default=ROOT / "docs" / "images" / "oos_headline_fixture.svg",
    )
    args = parser.parse_args()

    ohlcv, episodes, cost_bps = _episodes(args.ohlcv_seed, n_episodes=args.episodes)
    rows = _run_arms(ohlcv, episodes, cost_bps, tuple(args.seeds))
    report = {
        "evidence_tier": "fixture_demo",
        "ohlcv_seed": args.ohlcv_seed,
        "seeds": list(args.seeds),
        "n_episodes": len(episodes),
        "cost_bps": cost_bps,
        "api_cost_usd": 0.0,
        "rows": rows,
        "summary": _summarize(rows),
        "command": "python scripts/oos_headline_benchmark.py",
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.md_out.parent.mkdir(parents=True, exist_ok=True)
    args.svg_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    args.svg_out.write_text(_render_svg(report["summary"]), encoding="utf-8")
    try:
        svg_rel = str(args.svg_out.relative_to(args.md_out.parent))
    except ValueError:
        svg_rel = None
    args.md_out.write_text(_render_md(report, svg_rel=svg_rel), encoding="utf-8")
    def _label(path: Path) -> str:
        try:
            return str(path.relative_to(ROOT))
        except ValueError:
            return str(path)

    print(f"Wrote {_label(args.json_out)}")
    print(f"Wrote {_label(args.md_out)}")
    print(f"Wrote {_label(args.svg_out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
