from common import *
import random, collections
import numpy as np
from datetime import date,timedelta
from src.memory import MemoryService, MemoryQuery, Trial
from src.memory.beliefs import compute_beliefs
from src.gate import Ledger, LedgerIntegrityError, Gate

def main():
    rng=random.Random(123); nr=np.random.default_rng(123); out={}
    with tempfile.TemporaryDirectory() as d:
        svc=MemoryService(str(Path(d)/'m.db'),mode='read_write',include_undated=False)
        base=date(2020,1,1); trials=[]
        for i in range(200):
            end=base+timedelta(days=rng.randrange(365)); oos=end+timedelta(days=rng.randrange(1,100))
            trials.append(Trial(asset='SIM',strategy_type='momentum',params={'i':i},trial_id=f't{i}',data_end=end.isoformat(),oos_end=oos.isoformat(),oos_start=(end+timedelta(days=1)).isoformat(),oos_sharpe=None if i%10==0 else .4,oos_return=.2,oos_failure_mode='oos_decay',regime_label='near' if i<20 else 'far',regime_vec={'x':0.0 if i<20 else 10.0},is_sharpe=float(nr.normal()),is_n_days=1000))
        svc.record_trials(trials); leaks=0; visible=0; leaking_queries=0; partial_leaks=0; complete_leaks=0; truth={t.trial_id:t.oos_end for t in trials}
        t0=time.perf_counter()
        for _ in range(1000):
            cut=(base+timedelta(days=rng.randrange(470))).isoformat()
            rows=svc.visible_trials(MemoryQuery(as_of=cut))
            query_leak=False
            for t in rows:
                visible+=1
                future=truth[t.trial_id]>cut
                if t.data_end>cut or (future and any(getattr(t,k) is not None for k in ['oos_sharpe','oos_return','oos_max_dd','oos_start','oos_end','oos_source','oos_failure_mode'])):
                    leaks+=1; query_leak=True
                    if int(t.trial_id[1:])%10==0: partial_leaks+=1
                    else: complete_leaks+=1
            leaking_queries+=query_leak
        out['point_in_time']={'queries':1000,'visible_rows_checked':visible,'leaks':leaks,'leak_rate':leaks/visible,'queries_with_leaks':leaking_queries,'query_leak_rate':leaking_queries/1000,'partial_oos_fraction':0.1,'partial_record_leaks':partial_leaks,'complete_record_leaks':complete_leaks,'duration_s':time.perf_counter()-t0,'scope':'visible_trials market time, all OOS fields checked against original OOS end; includes 10% partial records with missing OOS Sharpe; no knowledge-time guarantee'}
        # Ground truth is the 20 explicitly planted near-regime trials. Graph returns claim/config nodes, not trials.
        q=MemoryQuery(as_of=None,asset='SIM',regime_label='near',regime_vec={'x':0.0})
        hits=svc.graph_search(q,regime_label='near',limit=10)
        ids=set(e.source_record_id for h in hits for e in h.evidence if e.source_record_type=='trial')
        relevant={f't{i}' for i in range(20)}
        out['graph_retrieval']={'k_nodes':10,'returned_nodes':len(hits),'unique_evidence_trials':len(ids),'relevant_evidence_trials':len(ids&relevant),'trial_evidence_precision':len(ids&relevant)/len(ids) if ids else None,'trial_evidence_recall':len(ids&relevant)/len(relevant),'note':'node retrieval; evidence-trial set is not conventional trial precision@k; graph uses categorical label not regime vector'}
        beliefs=svc.beliefs(q); ranked=[b.trial_ids[0] for b in beliefs[:10]]
        out['regime_beliefs']={'k':10,'precision_at_k':len(set(ranked)&relevant)/10,'recall_at_k':len(set(ranked)&relevant)/len(relevant),'returned':ranked}
        rankings=[]
        for n in [10,100,1000]:
            good=Trial(asset='SIM',strategy_type='momentum',params={'i':-1},is_sharpe=1.5,is_n_days=1000,data_end='2020-01-01')
            population=[good]+[Trial(asset='SIM',strategy_type='momentum',params={'i':i},is_sharpe=float(nr.normal(0,.5)),is_n_days=1000,data_end='2020-01-01') for i in range(n-1)]
            b=compute_beliefs(population,MemoryQuery(as_of=None)); target=next(x for x in b if x.params['i']==-1)
            rank=1+sum(x.shrunk>target.shrunk for x in b)
            rankings.append({'n_configs':n,'good_rank_by_shrunk':rank,'good_shrunk':target.shrunk,'good_deflation':target.deflation,'fraction_noise_below_good':(n-rank)/(n-1)})
        out['belief_deflation']=rankings
        lp=Path(d)/'ledger'; ledger=Ledger(lp)
        for i in range(20):
            with ledger.trial(config={'i':i},trial_id=str(i)) as x:x.record(scores=[.1,.2,.3])
        original=lp.read_bytes(); head=ledger.verify(); positions=rng.sample(range(len(original)),200); caught=0; undetected=[]
        for pos in positions:
            b=bytearray(original); b[pos]^=1; lp.write_bytes(b)
            try: ledger.verify(expected_head=head,expected_count=20)
            except (LedgerIntegrityError,UnicodeError): caught+=1
            else: undetected.append(pos)
        lp.write_bytes(original)
        out['tamper']={'flips':200,'detected':caught,'rate':caught/200,'undetected_offsets':undetected,'method':'single bit xor 1 at random distinct byte offsets, trusted head and count; Unicode decoding errors counted detected'}
        rates={}
        for typ,delta,metric in [('null',0,'score'),('edge',1.2,'score'),('null_sharpe',0,'validation_sharpe'),('edge_sharpe',1.2,'validation_sharpe')]:
            outcomes=collections.Counter(); t0=time.perf_counter()
            for i in range(50):
                ledger=Ledger(Path(d)/f'{typ}{i}.jsonl'); baseline=nr.normal(0,.4,12); candidate=baseline+delta+nr.normal(0,.4,12)
                for name,sc in [('inc',baseline),('candidate',candidate)]:
                    with ledger.trial(config=name,trial_id=name,family='f',metric=metric) as tr:tr.record(scores=sc.tolist(),n_obs=252)
                result=Gate(ledger,family='f',metric=metric,n_bootstrap=999,random_seed=i).evaluate('candidate','inc',protected_candidate=delta,protected_incumbent=0)
                outcomes[result.outcome]+=1
            rates[typ]={'n':50,'delta':delta,'metric':metric,'n_obs':252,'outcomes':dict(outcomes),'promotion_rate':outcomes['promote']/50,'elapsed_s':time.perf_counter()-t0}
        out['gate']=rates
    save('accuracy',out)
if __name__=='__main__':main()
