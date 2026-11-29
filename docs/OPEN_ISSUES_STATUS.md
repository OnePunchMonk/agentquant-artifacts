# Open GitHub issues (AgentQuant) — 2026-11-29

| Issue | Role | Done enough to close? | What's left |
| --- | --- | --- | --- |
| [#24](https://github.com/OnePunchMonk/AgentQuant/issues/24) | Hypothesis agent + technique benchmark | **No** (fixture tier only) | `HypothesisAgent` + 4 generators on **main**; offline `scripts/benchmark_hypothesis_techniques.py`, `docs/HYPOTHESIS_AGENT_BENCHMARK.md`; `experiments/24-hyde-regimes/` (stub HyDE). Missing vs acceptance: live learning curves, dashboard “winner per regime”, historical OOS benchmark, success metrics (Sharpe>0.55 etc.). |
| [#28](https://github.com/OnePunchMonk/AgentQuant/issues/28) | Budgeted self-improvement roadmap | **No** (P3 partial) | P0–P2 largely implemented per issue comments (harness config, fair arms, bounded mutation). **P3:** `export-memo` + [P3_RESEARCH_WORKSPACE.md](P3_RESEARCH_WORKSPACE.md) (fixture memos, no Streamlit in package). Still open: prospective paper research, matched **live** $ budget arms, “first release” headline if interpreted as market evidence. |
| [#49](https://github.com/OnePunchMonk/AgentQuant/issues/49) | Umbrella roadmap | **No** (stale checklist) | Living index; many children **closed** (#22–#23, #30–#32, #42, #47–#48, #31). Body still lists #48/#42 open — **needs refresh**. P1–P3 items (communication task-outcome, diffusion, sidecar hardening) largely unclosed. |
| [#55](https://github.com/OnePunchMonk/AgentQuant/issues/55) | Stretch from #48 | **No** (by design) | Calendar prospective, GPU autoresearch, sandbox code search, ledger-only reflect, external adoption. |

## Closed recently (context)

#42 (fixture OOS + prereg historical), #48 (gate/leakage code-complete), #47 (gate foundation).

## Suggested hygiene (owner)

1. Refresh #49 P0 lines: tick #42, #48; point gate stretch to #55; note #47 closed.  
2. #24: close **fixture scope** + spin **[STRETCH]** for live metrics / learning curves — or keep open until historical benchmark runs.  
3. #28: comment P0–P2 done; leave open for P3 prospective + live fair-search until owner sets cost ceiling.  
4. Do **not** close #28/#49 on artifacts-only work alone (board rule).

## Quick reproduce

```bash
# #24 offline
PYTHONPATH=AgentQuant python agentquant-artifacts/scripts/benchmark_hypothesis_techniques.py
# #28 P3 memo
agentquant export-memo --episodes 4
# #48 evidence (closed)
cat agentquant-artifacts/docs/GATE_EVIDENCE_REPORT.md
```