"""One offline shadow-policy comparison on independent synthetic fixtures."""
import json, statistics, time
from pathlib import Path
import numpy as np
from src.agent import idea_sidecar as sc
from src.agent.episode_splits import synthetic_ohlcv, build_episodes

rows = []
for data_seed in range(8):
    data = synthetic_ohlcv(seed=100 + data_seed, n_days=700, asset='SIM')
    ep = build_episodes(data, 'SIM', n_episodes=1, dev_days=400, holdout_days=100)[0]
    # Distinguish independent fixtures for deterministic policy seeds.
    ep.episode_id = f'fixture-{data_seed}'
    for seed in (7, 11, 19):
        for policy in (sc.HeuristicPolicy(), sc.RandomPolicy(seed)):
            start = time.perf_counter()
            rec = sc.run_shadow_episode(data, ep, policy, sc.Budget(5), 5.0, seed=seed, evidence_tier='fixture')
            rows.append({'fixture': data_seed, 'seed': seed, 'policy': policy.name,
                         'elapsed_s': time.perf_counter()-start, 'replay': sc.replay_matches(rec, policy),
                         'record': rec.to_dict()})

pairs = []
for i in range(0, len(rows), 2):
    a, b = rows[i:i+2]
    ar, br = a['record']['reward']['composite'], b['record']['reward']['composite']
    if ar is not None and br is not None:
        pairs.append({'fixture': a['fixture'], 'seed': a['seed'], 'delta': ar-br})
# Cluster by independent fixture, then bootstrap fixture means; repeated policy seeds are not independent.
clusters = [statistics.mean(p['delta'] for p in pairs if p['fixture']==f) for f in range(8) if any(p['fixture']==f for p in pairs)]
rng = np.random.default_rng(42)
ci = None
if len(clusters) > 1:
    means = np.mean(rng.choice(clusters, size=(10000, len(clusters)), replace=True), axis=1)
    ci = [float(x) for x in np.quantile(means, [0.025, 0.975])]
summary = {'evidence_tier': 'fixture', 'protocol': {'data_seeds': list(range(100,108)), 'policy_seeds': [7,11,19], 'dev_days': 400, 'holdout_days': 100, 'proposals': 5, 'cost_bps': 5, 'priors': 'none', 'failures': 'none', 'final_holdout_guard': False}, 'paired_complete': len(pairs), 'independent_fixture_clusters': len(clusters), 'paired_delta_mean_cluster_weighted': statistics.mean(clusters) if clusters else None, 'cluster_bootstrap_95_ci': ci, 'arms': {name: {'runs': len(group), 'ok': sum(r['record']['status']=='ok' for r in group), 'failed_evaluations': sum(r['record']['reward']['n_failed'] for r in group), 'proposals': sum(r['record']['dev_proposals_evaluated'] for r in group), 'replay_ok': sum(r['replay'] for r in group), 'median_elapsed_s': statistics.median(r['elapsed_s'] for r in group)} for name in ('heuristic_priority','random_uniform') for group in [[r for r in rows if r['policy']==name]]}, 'pairs': pairs}
out = Path(__file__).with_name('results.json')
out.write_text(json.dumps({'summary': summary, 'runs': rows}, indent=2))
print(json.dumps(summary, indent=2))
