"""Render a concise Markdown view from the checked-in offline demo artifacts."""
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def render() -> str:
    run = json.loads((HERE / "demo_run.json").read_text())
    manifest = json.loads((HERE / "demo_run.manifest.json").read_text())
    metadata = json.loads((HERE / "run_metadata.json").read_text())
    best = run["best"]
    lines = [
        "# Offline demo: one research decision",
        "",
        "> **Synthetic demo, not historical performance.** The input is locally generated synthetic price data; no credentials or external market data were used. This is an onboarding example, not evidence of a profitable trading strategy or of improved search-policy performance.",
        "",
        "## Decision",
        "",
        "**Search question:** among the momentum fast/slow window pairs tried on the synthetic `DEMO` series, which candidate passes the in-sample quality threshold, and what happens on the reserved holdout?",
        "",
        "Five grid-search candidates were attempted. The best in-sample candidate was `fast_window=20, slow_window=100` (Sharpe **{:.3f}**), so the reflect step accepted it at the in-sample quality gate. Its holdout Sharpe was **{:.3f}** and holdout return was **{:.1%}**. The holdout evaluator records these metrics; it does not veto the candidate or change the run status. The manifest still reports `{}`. This is a negative holdout signal, not an enforced rejection or promotion decision.".format(
            best["sharpe"], best["holdout_sharpe"], best["holdout_total_return"], manifest["run_status"]
        ),
        "",
        "## Candidates",
        "",
        "| Fast window | Slow window | In-sample Sharpe |",
        "|---:|---:|---:|",
    ]
    for candidate in manifest["attempted_candidates"]:
        params = candidate["params"]
        lines.append(
            f"| {params['fast_window']} | {params['slow_window']} | {candidate['sharpe']:.3f} |"
        )
    lines.extend(
        [
            "",
            "The holdout is reserved by the run (`time_boundary`: `{}`); search used only earlier synthetic data. The holdout value is a diagnostic for this one run, not a generalization claim.".format(manifest["time_boundary"]),
            "",
            "## Reproduce",
            "",
            "To rerun the workflow from the captured source revision, clone AgentQuant, check out commit `{}`, create and activate a virtual environment, and install the base package. For example: `git clone https://github.com/OnePunchMonk/AgentQuant.git && cd AgentQuant && git checkout {}`; then `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -e . && AGENTQUANT_RUNS_DIR=\"$(mktemp -d)\" python -m src.demo`. The demo writes `results/demo_run.json` relative to the checkout and needs no API keys or external market data. This regenerates a new run with a new ID and current synthetic date range, not a byte-identical copy. The captured raw output is [`demo_run.json`](demo_run.json), and its manifest with all tried candidates is [`demo_run.manifest.json`](demo_run.manifest.json).".format(metadata["source_commit"], metadata["source_commit"]),
            "",
            "To regenerate this Markdown from the checked-in artifacts, run `python render_demo_report.py` from this directory. The recorded run ID is `{}`.".format(manifest["run_id"]),
            "",
        ]
    )
    return "\n".join(lines)


if __name__ == "__main__":
    (HERE / "demo_report.md").write_text(render())
