from common import *
import tracemalloc, sqlite3, gc
from src.memory import MemoryService, MemoryQuery, Trial

def main():
    out={'description':'service API; seeded deterministic records; warmup + 5 repeats; times ms','sizes':[],'rss_unit':'bytes on macOS, KiB on Linux'}
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'mem.db'; svc=MemoryService(str(path),mode='read_write',include_undated=False)
        tracemalloc.start(); previous=0
        for n in [100,1000,10000,50000]:
            # Repeat bounded batches; separate loop measures the public batch API including commit per row.
            ts=[Trial(asset='SIM',strategy_type='momentum',params={'i':i%100},trial_id=f't{i:06}',run_id=f'r{i}',data_end='2020-01-01' if i%2 else '2021-01-01',regime_label='A' if i%2 else 'B',is_sharpe=.5,is_n_days=252) for i in range(previous,n)]
            t=time.perf_counter(); svc.record_trials(ts); elapsed=time.perf_counter()-t; del ts
            q=MemoryQuery(as_of=None,strategy_types=('momentum',),asset='SIM',regime_label='A')
            qa=MemoryQuery(as_of='2020-06-01',strategy_types=('momentum',),asset='SIM',regime_label='A')
            # tracemalloc materially distorts graph rebuild time: pause for latency and report separate peak.
            tracemalloc.stop(); gc.collect()
            reads={}
            for name,fn in [('visible',lambda:svc.visible_trials(q)),('visible_asof',lambda:svc.visible_trials(qa)),('beliefs',lambda:svc.beliefs(q)),('beliefs_asof',lambda:svc.beliefs(qa)),('graph',lambda:svc.graph_search(q,limit=10)),('graph_asof',lambda:svc.graph_search(qa,limit=10))]:
                reads[name]=measure(fn)
            tracemalloc.start(); svc.graph_search(q,limit=10); current,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
            with sqlite3.connect(path) as c: c.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            row={'trials':n,'increment':n-previous,'batch_write_total_s':elapsed,'write_ms_per_trial':1000*elapsed/(n-previous),'reads':reads,'db_bytes':path.stat().st_size,'bytes_per_1000_trials':path.stat().st_size*1000/n,'graph_python_peak_bytes':peak,'maxrss':rss()}
            out['sizes'].append(row); print('memory',n,round(elapsed,2),flush=True); save('memory',out); previous=n; tracemalloc.start()
        # Each observation is a separate record_trials call on a fresh set of ten rows.
        counter=[0]
        def writebatch():
            x=counter[0]; counter[0]+=1
            svc.record_trials([Trial(asset='SIM',strategy_type='momentum',params={'i':j},trial_id=f'probe{x}-{j}',data_end='2020-01-01') for j in range(10)])
        out['record_trials_10']=measure(writebatch)
        save('memory',out)
if __name__=='__main__': main()
