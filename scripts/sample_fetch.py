"""Shared sampling + fetching for pilot and main. Rate <=2 req/s via fetch.py;
429 raises and stops the run (recorded by caller)."""
import json, os, random, hashlib, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT+"/src")
from arm_gap.core import classify, raw_amd64_only
from arm_gap.fetch import fetch_repo, RateLimited
STRATA=[(1,100),(101,1000),(1001,5000),(5001,15000)]
def load_frame():
    return json.load(open(ROOT+"/data/frame.json"))["frame"]
def draw(frame,counts,seed):
    rng=random.Random(seed); sample=[]
    for i,(lo,hi) in enumerate(STRATA):
        pool=[x for x in frame if lo<=x["rank"]<=hi]
        chosen=pool if counts[i]>=len(pool) else rng.sample(pool,counts[i])
        for x in sorted(chosen,key=lambda y:y["rank"]):
            sample.append({**x,"stratum":i+1})
    return sample
def fetch_sample(sample,cache_dir,log=print):
    os.makedirs(cache_dir,exist_ok=True); rows=[]
    for idx,item in enumerate(sample):
        ns,name=item["name"].split("/",1)
        cache_path=os.path.join(cache_dir,f"{ns}__{name}.json")
        if os.path.exists(cache_path):
            rec=json.load(open(cache_path))
        else:
            rec=fetch_repo(ns,name)
            # slim repo payload (drop long descriptions) before caching
            if rec.get("repo"):
                rec["repo"]={k:v for k,v in rec["repo"].items() if k not in ("description","full_description")}
            json.dump(rec,open(cache_path,"w"))
        c=classify(rec["latest_status"],rec["latest"],rec["tags"])
        repo=rec.get("repo") or {}; latest=rec.get("latest") or {}
        amd=[im for im in (latest.get("images") or []) if im.get("os")=="linux" and im.get("architecture")=="amd64"]
        row={"item":item,"category":c["category"],"platforms":c["platforms"],
             "separate_arm_tags":c["separate_arm_tags"],
             "raw_amd64_only":raw_amd64_only(rec["latest_status"],rec["latest"]),
             "latest_status":rec["latest_status"],"repo_status":rec["repo_status"],
             "pull_count":repo.get("pull_count"),"star_count":repo.get("star_count"),
             "repo_last_updated":repo.get("last_updated"),"namespace":ns,
             "official":ns=="library",
             "latest_full_size":latest.get("full_size"),
             "amd64_size":amd[0].get("size") if amd else None,
             "latest_last_updated":latest.get("last_updated"),
             "tags_count":rec.get("tags_count"),"tags_searched":len(rec["tags"]),
             "tags_pages_fetched":rec.get("tags_pages_fetched"),
             "cache_file":os.path.basename(cache_path),
             "cache_sha256":hashlib.sha256(open(cache_path,"rb").read()).hexdigest()}
        rows.append(row)
        if (idx+1)%25==0 or idx==0: log(f"{idx+1}/{len(sample)} {item['name']} {c['category']}",flush=True)
    return rows
