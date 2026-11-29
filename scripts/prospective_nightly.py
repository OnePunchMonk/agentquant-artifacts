#!/usr/bin/env python3
"""Prospective nightly runner (#48 M3). Default: dry-run. Use --live for yfinance."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEDGER = ROOT.parent / "AgentQuant" / "prospective" / "ledger.jsonl"


def _dry_grade() -> dict:
    from src.gate.prospective import aggregate_scores, grade_forecast, validate_commitment

    committed_at = datetime.now(timezone.utc)
    commitment = {
        "harness_config_hash": "nightly-dry",
        "code_hash": "artifacts-dry",
        "params": {},
        "universe": ["SPY"],
        "horizon": 20,
        "start_date": "2099-02-01",
        "sharpe_interval": [0.0, 1.0],
        "excess_sign_prob": 0.5,
        "claim": "Dry-run nightly; not for README claims.",
    }
    validate_commitment(commitment, committed_at=committed_at)
    score = grade_forecast(commitment, realized_sharpe=0.0, realized_excess_return=0.0)
    return {"mode": "dry", "aggregate": aggregate_scores([score]), "commitment": commitment}


def _live_fetch_universe(tickers: list[str]) -> dict:
    import yfinance as yf

    out = {}
    for t in tickers:
        frame = yf.download(t, period="3mo", progress=False, auto_adjust=True)
        if frame is None or frame.empty:
            raise RuntimeError(f"no prices for {t}")
        out[t] = frame
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Fetch yfinance (network).")
    parser.add_argument("--json-out", type=Path, default=ROOT / "results" / "prospective_nightly.json")
    args = parser.parse_args()

    if args.live:
        data = _live_fetch_universe(["SPY"])
        report = {"mode": "live", "rows": int(sum(len(v) for v in data.values())), "note": "grading not wired yet"}
    else:
        report = _dry_grade()
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())