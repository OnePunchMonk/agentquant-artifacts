"""Reproduce future OOS metadata leak on an accepted partially populated Trial."""
from common import *
from src.memory import MemoryService, MemoryQuery, Trial
with tempfile.TemporaryDirectory() as d:
    svc=MemoryService(str(Path(d)/'m.db'),mode='read_write',include_undated=False)
    svc.record_trial(Trial(asset='SIM',strategy_type='momentum',params={},data_end='2020-01-01',oos_end='2021-01-01',oos_sharpe=None,oos_return=.2,oos_failure_mode='oos_decay'))
    row=svc.visible_trials(MemoryQuery(as_of='2020-06-01'))[0]
    print({'as_of':'2020-06-01','oos_end':row.oos_end,'oos_return':row.oos_return,'oos_failure_mode':row.oos_failure_mode})
    assert row.oos_end == '2021-01-01' and row.oos_failure_mode == 'oos_decay'
