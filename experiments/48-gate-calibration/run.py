#!/usr/bin/env python3
"""Pre-registered CPU-only simulation; no repository state writes."""
import os
import tempfile
os.environ['AGENTQUANT_RUNS_DIR'] = tempfile.mkdtemp(prefix='agentquant-runs-')
import hashlib
import json
import math
import platform
import time
from pathlib import Path
import numpy as np
from src.gate.gate import Gate

HERE = Path(__file__).resolve().parent
class MemoryLedger:
    def __init__(self, records): self.records = records
    def entries(self): return self.records[:]
    def append(self, kind, **fields): self.records.append({'type': kind, **fields})

def wilson(x, n):
    z=1.959963984540054; p=x/n; den=1+z*z/n
    mid=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [mid-half, mid+half]

def main():
    start=time.monotonic(); all_rows=[]; summary=[]
    for distribution in ('normal', 'centered_exponential'):
        for effect_index, effect in enumerate((0, .5, 1, 2)):
            for seed in range(1001, 1009):
                rng=np.random.default_rng(np.random.SeedSequence([seed, 0 if distribution=='normal' else 1, effect_index]))
                for rep in range(30):
                    scores=(rng.normal(size=(6,10)) if distribution=='normal' else rng.exponential(size=(6,10))-1)
                    scores[1] += effect*math.sqrt(2/10)
                    selected=int(1+np.argmax(scores[1:].mean(axis=1)))
                    records=[{'type':'trial','trial_id':str(j),'family':'f','metric':'score','direction':'max','scores':s.tolist()} for j,s in enumerate(scores)]
                    gate_seed=int(rng.integers(0,2**32))
                    decision=Gate(MemoryLedger(records), family='f', metric='score', n_bootstrap=999, random_seed=gate_seed).evaluate(str(selected),'0',protected_candidate=0,protected_incumbent=0)
                    delta=float(scores[selected].mean()-scores[0].mean())
                    all_rows.append({'distribution':distribution,'effect_se':effect,'seed':seed,'replicate':rep,'scores':scores.tolist(),'selected':selected,'bootstrap_seed':gate_seed,'gate_outcome':decision.outcome,'gate_p':decision.p_corrected,'gate_reason':decision.reason,'margin_promote':delta>1.645*math.sqrt(2/10)})
            rows=[r for r in all_rows if r['distribution']==distribution and r['effect_se']==effect]
            n=len(rows); g=sum(r['gate_outcome']=='promote' for r in rows); m=sum(r['margin_promote'] for r in rows)
            gp=sum(r['gate_outcome']=='promote' and r['selected']==1 for r in rows) if effect else None
            mp=sum(r['margin_promote'] and r['selected']==1 for r in rows) if effect else None
            summary.append({'distribution':distribution,'effect_se':effect,'families':n,'gate_any_count':g,'gate_any_rate':g/n,'gate_any_wilson95':wilson(g,n),'gate_correct_count':gp,'gate_correct_rate':gp/n if gp is not None else None,'margin_any_count':m,'margin_any_rate':m/n,'margin_correct_count':mp,'margin_correct_rate':mp/n if mp is not None else None})
            print(distribution,effect,g,m,gp,mp,flush=True)
    null=[s for s in summary if s['effect_se']==0]
    calibrated=all(.02<=s['gate_any_rate']<=.08 and s['gate_any_wilson95'][0]<=.05<=s['gate_any_wilson95'][1] for s in null)
    output={'protocol':'PREREGISTRATION.md','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'numpy':np.__version__,'python':platform.python_version(),'hardware':platform.platform()+'; '+platform.machine(),'cpu':platform.processor(),'wall_seconds':time.monotonic()-start,'calibration_pass':calibrated,'summary':summary,'families':all_rows}
    (HERE/'results'/'calibration.json').write_text(json.dumps(output,indent=2)+'\n')
    print('wall_seconds',output['wall_seconds'],'calibration_pass',calibrated,flush=True)
if __name__=='__main__': main()
