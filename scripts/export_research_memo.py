#!/usr/bin/env python3
"""Thin wrapper: ``agentquant export-memo`` / ``agentquant-export-memo`` (AgentQuant package)."""

from __future__ import annotations

import sys

try:
    from src.agent.export_memo import main
except ImportError as exc:
    raise SystemExit(
        "Install AgentQuant first: pip install -e /path/to/AgentQuant"
    ) from exc

if __name__ == "__main__":
    raise SystemExit(main())