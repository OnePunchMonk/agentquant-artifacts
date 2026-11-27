from common import *
import numpy as np,pandas as pd
from src.backtest.core import evaluate_window, common_warmup_bars

def main():
    rng=np.random.default_rng(123); out=[]
    for n in [250,500,1000,2500,5000]:
        idx=pd.bdate_range('2000-01-01',periods=n); close=100*np.exp(np.cumsum(rng.normal(0,.01,n)))
        df=pd.DataFrame({'Open':close,'High':close*1.01,'Low':close*.99,'Close':close,'Volume':1e6},index=idx)
        for slow in [20,100,200]:
            p={'fast_window':5,'slow_window':slow}
            for mode in ['whole','common']:
                warm=common_warmup_bars([p],n_bars=n); start=df.index[warm] if mode=='common' and warm else None
                s=measure(lambda:evaluate_window(df,'momentum',p,.0005,eval_start=start),n=10)
                out.append({'bars':n,'slow_window':slow,'mode':mode,'warmup_bars':warm if mode=='common' else 0,'scored_bars':n-(warm if mode=='common' and warm else 1),'configs_per_second':1000/s['median_ms'],'timing':s})
    save('backtest',{'rows':out})
if __name__=='__main__':main()
