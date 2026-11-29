# Open GitHub issues (AgentQuant) — 2026-11-29

| Issue | Role | Close when | Stretch / deferred |
| --- | --- | --- | --- |
| [#24](https://github.com/OnePunchMonk/AgentQuant/issues/24) | Hypothesis agent + benchmark | Fixture acceptance met (agent + offline benchmark + HyDE stub) | **[#55 § From #24](https://github.com/OnePunchMonk/AgentQuant/issues/55)** — live/historical metrics, learning curves, dashboard |
| [#28](https://github.com/OnePunchMonk/AgentQuant/issues/28) | Self-improving research roadmap | P0–P3 **fixture** acceptance (fair arms, mutation, export-memo) | **[#55 § From #28](https://github.com/OnePunchMonk/AgentQuant/issues/55)** — prospective paper research, live $ arms, historical headline |
| [#49](https://github.com/OnePunchMonk/AgentQuant/issues/49) | Umbrella roadmap | Non-stretch P0–P3 lines with CI evidence (refresh checklist first) | **[#55 § From #49](https://github.com/OnePunchMonk/AgentQuant/issues/55)** — communication task-outcome, RL hardening, diffusion at scale |
| [#55](https://github.com/OnePunchMonk/AgentQuant/issues/55) | **Only stretch backlog** | All deferred checkboxes or owner waiver | — |

**Rule:** do **not** create new `[STRETCH ISSUE]` tickets; append to #55.

## Code-complete / closed

#42, #48, #47, #22, #23, #30, #31, #32, #19, #20.

## Parent issue — what’s done (fixture / main)

**#24:** `HypothesisAgent`, four generators, `benchmark_hypothesis_techniques.py`, `24-hyde-regimes/`.

**#28:** Harness config, fair search arms, bounded mutation, `export-memo`, [P3_RESEARCH_WORKSPACE.md](P3_RESEARCH_WORKSPACE.md).

**#49:** Refresh body: tick #42, #48, #47, #32; link stretch to #55 only.

## Quick reproduce (non-stretch)

```bash
PYTHONPATH=AgentQuant python agentquant-artifacts/scripts/benchmark_hypothesis_techniques.py
agentquant export-memo --episodes 4
```