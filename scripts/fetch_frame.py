import urllib.request, gzip, json, hashlib, time, os
from concurrent.futures import ThreadPoolExecutor
BASE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"data")
os.makedirs(BASE+"/frame_pages",exist_ok=True)
def fetch(page):
    path=f"{BASE}/frame_pages/page{page:03d}.json"
    if os.path.exists(path): return page, json.load(open(path))
    url=f"https://packages.ecosyste.ms/api/v1/registries/hub.docker.com/packages?sort=downloads&order=desc&per_page=100&page={page}"
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"ArmGap-research/0.1","Accept-Encoding":"gzip"})
            with urllib.request.urlopen(req,timeout=120) as r:
                if r.status==429: raise SystemExit("429 stop")
                d=r.read()
                if r.headers.get('Content-Encoding')=='gzip': d=gzip.decompress(d)
            j=json.loads(d)
            slim=[{"name":x["name"],"namespace":x.get("namespace"),"downloads":x.get("downloads"),"downloads_period":x.get("downloads_period"),"latest_release_published_at":x.get("latest_release_published_at"),"versions_count":x.get("versions_count")} for x in j]
            rec={"page":page,"url":url,"sha256_raw":hashlib.sha256(d).hexdigest(),"bytes_raw":len(d),"items":slim}
            json.dump(rec,open(path,"w")); return page,rec
        except SystemExit: raise
        except Exception as e:
            print(page,"retry",attempt,e,flush=True); time.sleep(3*(attempt+1))
    raise RuntimeError(f"page {page} failed")
pages={}
with ThreadPoolExecutor(max_workers=4) as ex:
    for page,rec in ex.map(fetch,range(1,151)):
        pages[page]=rec
        if page%25==0: print("done",page,flush=True)
frame=[]
for p in range(1,151):
    for i,it in enumerate(pages[p]["items"]): frame.append({"rank":(p-1)*100+i+1,**it})
assert len(frame)==15000
names=[x["name"] for x in frame]
print("unique",len(set(names)),"first",frame[0],"100th",frame[99],"last",frame[-1])
print("monotonic violations",sum(1 for a,b in zip(frame,frame[1:]) if (a["downloads"] or 0)<(b["downloads"] or 0)))
print("periods",set(x["downloads_period"] for x in frame))
print("no-slash",sum(1 for n in names if "/" not in n),"library",sum(1 for n in names if n.startswith("library/")))
print("dupes",[n for n in set(names) if names.count(n)>1][:10])
meta={"source":"ecosyste.ms packages API registries/hub.docker.com/packages sort=downloads order=desc per_page=100 pages1-150","fetched_date":"2026-12-24","n":len(frame),"unique_names":len(set(names)),"page_sha256":[pages[p]["sha256_raw"] for p in range(1,151)]}
json.dump({"meta":meta,"frame":frame},open(BASE+"/frame.json","w"),indent=1)
print("frame sha",hashlib.sha256(open(BASE+"/frame.json","rb").read()).hexdigest())
