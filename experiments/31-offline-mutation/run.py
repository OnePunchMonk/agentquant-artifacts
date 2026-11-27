#!/usr/bin/env python3
"""Preregistered offline issue #31 comparison; see PREREGISTRATION.md."""
import json
import os
import platform
import sys
import time
import traceback
from pathlib import Path

os.environ['AGENTQUANT_OFFLINE'] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
sys.dont_write_bytecode = True
import numpy as np
from src.agent.episode_splits import synthetic_ohlcv, build_episodes
from src.agent.harness_config import harness_v1_base
from src.agent.search_arms import EpisodeResult, run_mutation_agent_arm

ROOT = Path(__file__).resolve().parents[2]
SEEDS = [7, 11, 19, 23, 29, 31, 37, 41]
DATA_SEEDS = [4101, 9103]
OUT = ROOT / 'results/31-offline-mutation.json'


def summarize(rows, data_seed):
    data = [r for r in rows if r['data_seed'] == data_seed]
    if len(data) != 96 or any(r.get('status') != 'ok' for r in data):
        return {'status': 'incomplete', 'rows': len(data)}
    means = {}
    for mode in ['evidence_conditioned', 'random']:
        means[mode] = [float(np.mean([r['holdout_net_return'] for r in data
                         if r['mode'] == mode and r['seed'] == seed])) for seed in SEEDS]
    delta = np.array(means['evidence_conditioned']) - np.array(means['random'])
    rng = np.random.default_rng(20261128)
    boot = rng.choice(delta, size=(10000, len(SEEDS)), replace=True).mean(axis=1)
    return {'status': 'complete', 'per_seed_arm_means': means,
            'per_seed_differences': delta.tolist(),
            'arm_summary': {k: {'mean': float(np.mean(v)), 'sample_sd': float(np.std(v, ddof=1))}
                            for k, v in means.items()},
            'difference_mean': float(delta.mean()), 'difference_sample_sd': float(delta.std(ddof=1)),
            'ci95': np.quantile(boot, [0.025, 0.975]).tolist(),
            'positive': int(np.sum(delta > 0)), 'zero': int(np.sum(delta == 0)),
            'negative': int(np.sum(delta < 0))}


def main():
    start = time.monotonic()
    report = {'preregistration': 'experiments/31-offline-mutation/PREREGISTRATION.md',
              'seeds': SEEDS, 'data_seeds': DATA_SEEDS, 'episodes': {}, 'rows': [],
              'hardware': {'platform': platform.platform(), 'machine': platform.machine(),
                           'processor': platform.processor(), 'logical_cpus': os.cpu_count(),
                           'python': sys.version}, 'budget': {'iterations_max': 1, 'cost_bps': 5,
                           'llm_calls': 0, 'mutations_per_arm_episode': 1}}
    # Fixed fixture, not an observed or inferred holdout result.
    fixture = EpisodeResult('fixture', 'fixture', 0, [], None, 0.0, 0.4, 0.0, 0, 0.0, 'ok')
    for data_seed in DATA_SEEDS:
        data = synthetic_ohlcv(seed=data_seed, n_days=1680, asset='SIM')
        episodes = build_episodes(data, 'SIM', n_episodes=6, dev_days=220, holdout_days=60)
        assert len(episodes) == 6
        report['episodes'][str(data_seed)] = [ep.to_dict() for ep in episodes]
        for seed in SEEDS:
            for ep in episodes:
                for mode in ['evidence_conditioned', 'random']:
                    try:
                        result, record, child = run_mutation_agent_arm(
                            data, ep, seed, 5.0, harness_v1_base(), fixture, mode,
                            max_iterations=1, live=False)
                        row = result.to_dict()
                        row.update({'data_seed': data_seed, 'mode': mode, 'mutation': record,
                                    'child_prompt_template': child.prompt_template})
                    except Exception:
                        row = {'data_seed': data_seed, 'mode': mode, 'seed': seed,
                               'episode_id': ep.episode_id, 'status': 'exception',
                               'error': traceback.format_exc()}
                    report['rows'].append(row)
                OUT.write_text(json.dumps(report, indent=2, default=str))
            print(f'data={data_seed} seed={seed} elapsed={time.monotonic()-start:.1f}s', flush=True)
    report['summaries'] = {str(s): summarize(report['rows'], s) for s in DATA_SEEDS}
    a, b = (report['summaries'][str(s)] for s in DATA_SEEDS)
    stable = False
    if a['status'] == b['status'] == 'complete':
        lo, hi = a['ci95']
        stable = ((a['positive'] >= 7 and lo > 0 and b['difference_mean'] > 0) or
                  (a['negative'] >= 7 and hi < 0 and b['difference_mean'] < 0))
    report['stable'] = bool(stable)
    report['wall_time_seconds'] = time.monotonic()-start
    OUT.write_text(json.dumps(report, indent=2, default=str))
    print(json.dumps(report['summaries'], indent=2))
    print(f"stable={stable}; wall={report['wall_time_seconds']:.2f}s")

if __name__ == '__main__':
    main()
