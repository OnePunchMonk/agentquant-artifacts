# AgentQuant dashboard

Streamlit dashboard for [AgentQuant](https://github.com/OnePunchMonk/AgentQuant). It was moved here from `src/app` so the main repo stays a production package.

```bash
git clone https://github.com/OnePunchMonk/AgentQuant && cd AgentQuant && pip install -e ".[llm,data]"
pip install -r <path-to>/agentquant-artifacts/app/requirements.txt
cd <path-to>/AgentQuant && streamlit run <path-to>/agentquant-artifacts/app/streamlit_app.py
```

Run it from the AgentQuant checkout: the dashboard reads `experiments/` and `results/` there and imports `experiments.results_store`.

| File | Role |
|---|---|
| `streamlit_app.py` | the app |
| `workspace.py` | loads experiment runs and builds the research memo (was `src/research/workspace.py`) |
| `plots.py` | plotting helpers (not imported by the app) |
| `tests/test_workspace.py` | `pytest app/tests` from this directory |
