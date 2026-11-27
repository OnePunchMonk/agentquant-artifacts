"""Offline sidecar pilot using the fair-search suite's episode construction."""
import json, time, importlib.util
from pathlib import Path
from src.agent import idea_sidecar as sc
from src.agent.episode_splits import synthetic_ohlcv, build_episodes
from src.agent.search_arms import run_random_search_arm, run_grid_search_arm
from src.agent.parameter_grid import ParameterGrid

root = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('fair_suite', root/'benchmarks/fair_search_benchmark.py')
fair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fair)
data = synthetic_ohlcv(seed=7, n_days=1500, asset='SIM')
episodes = build_episodes(data, 'SIM', n_episodes=3, dev_days=220, holdout_days=60)
seeds = [7,11,19]
rows = {k: [] for k in ('shadow_heuristic', 'shadow_random', 'suite_random', 'suite_grid')}
trajectories = []
for ep in episodes:
    for seed in seeds:
        for name, policy in [('shadow_heuristic',sc.HeuristicPolicy()), ('shadow_random',sc.RandomPolicy(seed))]:
            start = time.perf_counter()
            rec = sc.run_shadow_episode(data, ep, policy, sc.Budget(8), 5.0, seed=seed, evidence_tier='fixture')
            elapsed = time.perf_counter() - start
            d = rec.to_dict()
            trajectories.append(d)
            rows[name].append({'episode_id':ep.episode_id, 'seed':seed, 'status':rec.status,
              'holdout_net_return':rec.reward.holdout_net_return, 'holdout_max_drawdown':rec.reward.holdout_max_drawdown,
              'holdout_turnover':rec.reward.holdout_turnover, 'n_candidates':rec.dev_proposals_evaluated,
              'n_failed':rec.reward.n_failed, 'tool_calls':0, 'wall_time_s':elapsed,
              'winner_params':rec.winner_params, 'replay_ok':sc.replay_matches(rec, policy)})
        rows['suite_random'].append(run_random_search_arm(data, ep, seed, 5.0, k=8).to_dict())
        rows['suite_grid'].append(run_grid_search_arm(data, ep, seed, 5.0).to_dict())
report = {'evidence_tier':'fixture', 'protocol':{'source':'fair_search_benchmark.py default episode construction', 'data_seed':7, 'seeds':seeds, 'episodes':[e.to_dict() for e in episodes], 'dev_days':220, 'holdout_days':60, 'cost_bps':5, 'grid_size':len(ParameterGrid().get_grid('momentum')), 'shadow_budget':8, 'priors':[], 'failures':[], 'guarded_final_holdout':False}, 'limitations':['Synthetic fixtures; not real-market or external benchmark.', 'Sidecar requires dev Sharpe >= 0.3; suite random and grid do not apply that gate.', 'Suite grid is exhaustive and thus has a different proposal budget.', 'Agent/mutation arms not run: their offline fallback is not a live evidence-conditioned comparison and warmup can fail.', 'Fewer than five episodes: no uncertainty interval.'], 'arms':{name:{'summary':fair._summarize(r), 'results':r} for name,r in rows.items()}, 'paired_shadow_minus_random':fair._paired_comparison(rows['shadow_random'], rows['shadow_heuristic']), 'trajectories':trajectories}
Path(__file__).with_name('fair_suite_results.json').write_text(json.dumps(report, indent=2, default=str))
print(json.dumps({k:v for k,v in report.items() if k not in ('trajectories','arms')},indent=2))
print(json.dumps({k:v['summary'] for k,v in report['arms'].items()},indent=2))
