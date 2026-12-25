import sys,json,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__))))
from sample_fetch import *
from collections import Counter
frame=load_frame()
sample=draw(frame,[100,150,150,150],20261224)
json.dump(sample,open(ROOT+"/data/sample.json","w"),indent=1)
try:
    rows=fetch_sample(sample,ROOT+"/data/cache")
except RateLimited as e:
    open(ROOT+"/data/fetch.log","a").write(f"429 STOP {e}\n"); print("429 STOP",e); raise SystemExit(3)
with open(ROOT+"/data/snapshot.jsonl","w") as f:
    for r in rows: f.write(json.dumps(r)+"\n")
print(Counter(r["category"] for r in rows))
for s in range(1,5): print(s,Counter(r["category"] for r in rows if r["item"]["stratum"]==s))
