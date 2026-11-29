# Historical out-of-sample headline (preregistered, not run)

This protocol is the **live-data tier** called out in [AgentQuant #42](https://github.com/OnePunchMonk/AgentQuant/issues/42). It has **not** been executed here: it requires a model API budget and owner-approved cost ceiling.

## Question

On untouched calendar years, does evidence-conditioned search improve sealed holdout Sharpe versus frozen and random mutation arms at matched proposal and backtest budgets?

## Split

| Window | Calendar | Use |
| --- | --- | --- |
| Search / train | 2015–2021 | Proposals and in-episode search |
| Select | 2022 | Choose incumbent / policy |
| Report only | 2023–2025 | Sealed holdout metrics; never used for search |

## Arms (#31)

Frozen agent, random mutation, diagnosis-conditioned (evidence) mutation, plus fixed and search baselines at matched iteration and candidate caps.

## Statistics

- Five RNG seeds per arm (preregistered list before run).
- Primary: mean holdout Sharpe on 2023–2025 per arm.
- Inference: paired bootstrap 95% CI on seed-level differences versus frozen control; publish result even if null.

## Cost

- Proposal model: Haiku-class (or owner-specified cap).
- Rough order of magnitude: a few USD in API calls for the matched grid; no GPU.

## Execution gate

1. Owner sets `MAX_API_USD` for the run.
2. Implement runner in `agentquant-artifacts/scripts/` (no new scripts on AgentQuant main).
3. Write raw JSON under `results/` and a results markdown linked from the AgentQuant README.
4. Do **not** replace the [fixture table](OUT_OF_SAMPLE_HEADLINE.md); label evidence tier `historical_oos` separately.

## Current status

**Not started.** The linked [fixture benchmark](OUT_OF_SAMPLE_HEADLINE.md) satisfies #42 wiring acceptance at tier `fixture_demo` only.