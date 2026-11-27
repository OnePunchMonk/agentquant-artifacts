import os, tempfile, time, json, statistics, math, resource, sys
def _offline_audit(event, args):
    if event == "socket.connect": raise RuntimeError("Network connections are disabled in engineering benchmarks")
sys.addaudithook(_offline_audit)
from pathlib import Path
os.environ['AGENTQUANT_OFFLINE']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
for key in ('ANTHROPIC_API_KEY','OPENAI_API_KEY','GOOGLE_API_KEY','GEMINI_API_KEY'): os.environ.pop(key,None)
_ROOT=tempfile.TemporaryDirectory(prefix='agentquant-engineering-')
os.environ['AGENTQUANT_RUNS_DIR']=_ROOT.name
ROOT=Path(__file__).resolve().parent.parent

def stats(values):
    s=sorted(values); return {'n':len(s),'median_ms':statistics.median(s)*1000,'p95_ms':s[math.ceil(.95*len(s))-1]*1000,'min_ms':s[0]*1000,'max_ms':s[-1]*1000,'samples_ms':[x*1000 for x in values]}
def measure(fn,n=5):
    fn(); values=[]
    for _ in range(n):
        t=time.perf_counter(); fn(); values.append(time.perf_counter()-t)
    return stats(values)
def save(name,data):
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results'/('engineering-'+name+'.json')).write_text(json.dumps(data,indent=2,default=str))
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
