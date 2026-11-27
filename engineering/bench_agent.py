from common import *
from common import _ROOT
import logging, threading, concurrent.futures, collections, warnings, sys, json, sqlite3
warnings.filterwarnings('ignore', category=FutureWarning)
os.environ['AGENTQUANT_ASSISTANT_TOOLS']='1'
import numpy as np,pandas as pd
from src.agent import agent_graph as ag
from src.agent.proposal_generator import Proposal, ProposalGenerator
from src.agent.parameter_grid import ParameterGrid
from src.agent.harness_config import HarnessConfig
from src.memory import MemoryService
from src.utils.config import config
logging.disable(logging.CRITICAL)
local=threading.local(); timings={}; original_generator=ag.ProposalGenerator
original_side=ag._run_assistant_sidecar_context
# Offline fake planner: structured on-grid output and explicit simulated latency/token accounting.
class MockPlanner:
    def is_available(self): return True
    def generate_proposals(self,prompt,n=5):
        time.sleep(getattr(local,'latency',0)); local.tokens=getattr(local,'tokens',0)+int(os.getenv('AGENTQUANT_MOCK_INPUT_TOKENS','500')); local.outtokens=getattr(local,'outtokens',0)+int(os.getenv('AGENTQUANT_MOCK_OUTPUT_TOKENS','100'))
        return [{**p,'reasoning':'mock structured proposal','confidence':.8} for p in ParameterGrid().get_grid('momentum')[:n]]
class MockGenerator(original_generator):
    def __init__(self): super().__init__(planner=MockPlanner(),use_alpha_memory=False)
ag.ProposalGenerator=MockGenerator

def mock_tools(state,strategy_type,context,iteration,harness):
    if getattr(local,'sidecars',False): original_side(state,strategy_type,context,iteration)
    return []
ag._hypothesize_with_tools=mock_tools

def wrap(obj,name,label):
    orig=getattr(obj,name)
    def f(*a,**kw):
        t=time.perf_counter()
        try:return orig(*a,**kw)
        finally:
            if hasattr(local,'times'): local.times[label]=local.times.get(label,0)+time.perf_counter()-t
    setattr(obj,name,f)
for name in ['analyze_node','hypothesize_node','backtest_node','reflect_node','holdout_eval_node','store_node']:
    wrap(ag,name,name.replace('_node',''))
wrap(ag,'_run_assistant_sidecar_context','sidecars')
# wrapper must be referenced through wrapped symbol by mock_tools
original_side=ag._run_assistant_sidecar_context
for name in ['recall','record_trial','attach_oos','record_note','graph_search']:
    wrap(MemoryService,name,'memory')

def main():
    rng=np.random.default_rng(100); n=500; idx=pd.bdate_range('2018-01-01',periods=n); close=100*np.exp(np.cumsum(rng.normal(0,.01,n)))
    df=pd.DataFrame({'Open':close,'High':close*1.01,'Low':close*.99,'Close':close,'Volume':1e6},index=idx); data={'SIM':df}
    # Read/write runs share one temp SQLite DB. Fixed single iteration, forced status reflects actual Sharpe threshold.
    def run(side=False,latency=0):
        local.times={}; local.latency=latency; local.sidecars=side; local.tokens=0; local.outtokens=0
        hc=HarnessConfig(version='bench',epoch=0,created='2020-01-01',use_tools=side,min_acceptable_sharpe=.3)
        t=time.perf_counter(); state=ag.run_agent(data,asset='SIM',max_iterations=1,harness_config=hc); elapsed=time.perf_counter()-t
        return {'seconds':elapsed,'nodes':dict(local.times),'status':state['run_status'],'iterations':state['iteration'],'trials':len(state['all_results']),'input_tokens':local.tokens,'output_tokens':local.outtokens,'holdout':bool(state.get('best_result') and state['best_result'].get('holdout_sharpe') is not None),'sidecar_results':len(state.get('assistant_tool_results',[])), 'sidecar_statuses':[x.get('status', x.get('ok')) for x in state.get('assistant_tool_results',[])]}
    out={'description':'actual run_agent; 500 seeded bars; one iteration, five real backtests, one holdout; mock proposal planner; sidecar mode executes real advisory sidecar context then mock planner fallback','scenarios':{},'concurrency':{}}
    concurrency_only='--concurrency-only' in sys.argv
    if concurrency_only: out=json.loads((ROOT/'results'/'engineering-agent.json').read_text())
    run()
    scenarios=[] if concurrency_only else [(False,0,30),(True,0,30),(False,.2,30),(False,.8,30)]
    for side,lat,nruns in scenarios:
        label=f'sidecar_{side}_latency_{int(lat*1000)}ms'; config.results_db_path=str(Path(_ROOT.name) / (label+'.db')); run(side,lat); rows=[run(side,lat) for _ in range(nruns)]
        out['scenarios'][label]={'total':stats([r['seconds'] for r in rows]),'nodes':{k:stats([r['nodes'].get(k,0) for r in rows]) for k in ['analyze','hypothesize','backtest','reflect','holdout_eval','store','memory','sidecars']},'status_counts':dict(collections.Counter(r['status'] for r in rows)),'trials':dict(collections.Counter(r['trials'] for r in rows)),'holdout_success':sum(r['holdout'] for r in rows),'raw':rows}
        save('agent',out); print(label,flush=True)
    config.results_db_path=str(Path(_ROOT.name)/'concurrent.db')
    for workers in [1,2,4]:
        samples=[]; failures=[]; counts=[]
        for rep in range(5):
            t=time.perf_counter()
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                futures=[pool.submit(run,False,0) for _ in range(workers)]
                for f in futures:
                    try:
                        r=f.result()
                        if r['trials'] != 5 or not r['holdout']: failures.append('incomplete: '+str(r))
                    except Exception as e:failures.append(repr(e))
            samples.append(time.perf_counter()-t)
            with sqlite3.connect(config.results_db_path) as c: counts.append(c.execute('SELECT count(*) FROM mem_trials').fetchone()[0])
        out['concurrency'][str(workers)]={'batch':stats(samples),'runs_per_second':workers/(np.median(samples)),'errors':failures,'cumulative_persisted_trial_counts':counts,'expected_new_trials_per_batch':workers*5}
        save('agent',out)
if __name__=='__main__':main()
