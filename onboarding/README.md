# Five-minute research walkthrough

This is a compact, no-key sample of one complete AgentQuant decision. It uses the existing offline demo rather than adding another demo path.

1. Read the [sample report](demo_report.md): five momentum parameter pairs were searched, the strongest in-sample candidate passed the quality gate, and the holdout produced a negative score. The software records that score but does not automatically reject or promote the candidate based on it.
2. Inspect the raw [demo output](demo_run.json) and [run manifest](demo_run.manifest.json). They share run ID `eccf7402c251`; the manifest records all five attempted candidates and their in-sample scores.
3. Regenerate from a clean checkout at the source commit in [run metadata](run_metadata.json), following the exact command sequence in the report. No optional extras, credentials, or network data are required. The command uses a fresh temporary `AGENTQUANT_RUNS_DIR`.

The report labels the run as **synthetic**. `src.demo.make_demo_data` generates 900 price rows with seed 7; these are not historical prices. The checked-in output is one captured run, while rerunning generates a new run ID and date range. The run manifest remains `passed_quality_gate`: the reflect step accepted the in-sample candidate, then the holdout evaluator recorded a negative score without vetoing it. It does not demonstrate that the search policy improves over a baseline.

`render_demo_report.py` renders the Markdown report from the checked-in output, manifest, and metadata without installing AgentQuant.

## Capture status

This artifact was generated locally on 2026-11-28 with a fresh empty state directory and no optional model credentials. No first-time-user pilot has been conducted. The five-person acceptance target in issue #29 remains unmeasured.
