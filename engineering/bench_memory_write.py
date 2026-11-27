"""Compare public per-row commit API with an experimental single-transaction bulk insert."""
from common import *
from src.memory import MemoryService,Trial

def main():
    with tempfile.TemporaryDirectory() as d:
        svc=MemoryService(str(Path(d)/'m.db'),mode='read_write'); svc.record_trial(Trial(asset='SIM',strategy_type='momentum',params={}))
        counter=[0]
        def records(n):
            counter[0]+=1
            return [Trial(asset='SIM',strategy_type='momentum',params={'i':i},trial_id=f'{counter[0]}-{i}',data_end='2020-01-01') for i in range(n)]
        def individual(): svc.record_trial(records(1)[0])
        def batch():svc.record_trials(records(100))
        def bulk():
            rows=[t.to_row() for t in records(100)]; columns=', '.join(rows[0]); placeholders=', '.join(':'+x for x in rows[0])
            with svc._conn() as conn:conn.executemany(f'INSERT OR REPLACE INTO mem_trials ({columns}) VALUES ({placeholders})',rows)
        out={'description':'same service schema and serialization; experimental one-transaction executemany is not the public API; independent new rows per call; warmup and five repeats','single':measure(individual,n=10),'public_batch_100':measure(batch),'prototype_batch_100':measure(bulk)}
        save('memory-write',out)
if __name__=='__main__':main()
