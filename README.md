# agentquant-artifacts

Docs, diagrams, screenshots, notebooks and planning notes for [AgentQuant](https://github.com/OnePunchMonk/AgentQuant).
The code, tests, CI and the result files that CI checks stay in that repo. This repo holds everything else.

| Path | What is in it |
|---|---|
| `docs/` | Design docs and experiment write-ups (memory layer, sidecars, benchmarks, tool contract, paper draft). `docs/diagrams/` has the figures. |
| `notes/` | Planning and history: DESIGN, ROADMAP, LEARNINGS, harness-evolution guide and results. |
| `optimizations/` | Measured runtime improvements with before and after diagrams. |
| `notebooks/` | Colab and demo notebooks. |
| `screenshots/` | App screenshots. |
| `harnesskit_spec/` | The harnesskit spec (`harness.yaml`, system prompt) for the AgentQuant harness. |

Files were copied from AgentQuant at commit `da6dccc`; their earlier history is in that repo's log.
Some docs mention paths like `src/...` or `scripts/...`; those live in the AgentQuant repo.
