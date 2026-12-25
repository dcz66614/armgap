import json,os,math,random,hashlib
from collections import Counter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=[json.loads(l) for l in open(ROOT+"/data/snapshot.jsonl")]
frame=json.load(open(ROOT+"/data/frame.json"))
POP=[100,900,4000,10000]; N=sum(POP)
def wilson(k,n,z=1.959964):
    if n==0: return None
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,c-h),min(1,c+h)]
def rate(k,n): return {"k":k,"n":n,"pct":round(100*k/n,2) if n else None,"wilson95":[round(100*x,2) for x in wilson(k,n)] if n else None}
ok=[r for r in rows if r["category"]!="fetch_error"]
CATS=["has_arm64_latest","separate_tag_resolved","truly_unresolved","no_latest_tag","no_linux_amd64"]
def weighted(pred):
    est=0; var=0; per=[]
    for i in range(4):
        s=[r for r in ok if r["item"]["stratum"]==i+1]; n=len(s); k=sum(1 for r in s if pred(r)); p=k/n if n else 0
        W=POP[i]/N; est+=W*p
        if n>1 and n<POP[i]: var+=W*W*(1-n/POP[i])*p*(1-p)/(n-1)
        per.append({"stratum":i+1,"pop":POP[i],"n":n,"k":k,"pct":round(100*p,2),
                    "wilson95":None if i==0 else [round(100*x,2) for x in wilson(k,n)]})
    se=math.sqrt(var)
    return {"pct":round(100*est,2),"ci95_fpc":[round(100*max(0,est-1.959964*se),2),round(100*min(1,est+1.959964*se),2)],"per_stratum":per}
tu=[r for r in ok if r["category"]=="truly_unresolved"]
def _wcomp(keyfn,subset):
    groups={}
    for r in subset: groups.setdefault(keyfn(r),[]).append(r)
    X=sum(POP[i]*(sum(1 for r in ok if r["item"]["stratum"]==i+1 and r in subset)/max(1,sum(1 for r in ok if r["item"]["stratum"]==i+1))) for i in range(4))
    out={}
    for g,rs in sorted(groups.items(),key=lambda kv:str(kv[0])):
        idset={id(r) for r in rs}; subids={id(r) for r in subset}
        Y=sum(POP[i]*(sum(1 for r in rs if r["item"]["stratum"]==i+1)/max(1,sum(1 for r in ok if r["item"]["stratum"]==i+1))) for i in range(4))
        R=Y/X if X else 0; var=0.0
        for i in range(4):
            s=[r for r in ok if r["item"]["stratum"]==i+1]; n=len(s)
            if n<=1 or n>=POP[i]: continue
            vals=[(1.0 if id(r) in idset else 0.0)-R*(1.0 if id(r) in subids else 0.0) for r in s]
            m=sum(vals)/n; svar=sum((v-m)**2 for v in vals)/(n-1)
            var+=POP[i]**2*(1-n/POP[i])/n*svar
        se=(var**0.5)/X if X else 0
        out[str(g)]={"sample_k":len(rs),"sample_share_pct":round(100*len(rs)/len(subset),2) if subset else None,
          "estimated_frame_count":round(Y,1),"weighted_share_pct":round(100*R,2),
          "weighted_share_ci95":[round(100*max(0,R-1.959964*se),2),round(100*min(1,R+1.959964*se),2)]}
    return out
def pull_band(p):
    if p is None: return "unknown"
    for lim,label in [(10**6,"<=1M"),(10**7,"1-10M"),(10**8,"10-100M"),(10**9,"100M-1B")]:
        if p<=lim: return label
    return ">1B"
def size_band(s):
    if s is None: return "unknown"
    for lim,label in [(10*2**20,"<=10MiB"),(50*2**20,"10-50MiB"),(200*2**20,"50-200MiB"),(10**9,"200MiB-1GB")]:
        if s<=lim: return label
    return ">1GB"
def year(r):
    v=r.get("repo_last_updated")
    return v[:4] if v else "unknown"
summary={"project":"P076 ArmGap","fetch_date":"2026-12-24","n_records":len(rows),"n_ok":len(ok),
 "fetch_errors":[{"name":r["item"]["name"],"latest_status":r["latest_status"]} for r in rows if r["category"]=="fetch_error"],
 "frame":{"source":"ecosyste.ms packages API hub.docker.com sort=downloads desc per_page=100 pages1-150","n":15000,
   "sha256":hashlib.sha256(open(ROOT+"/data/frame.json","rb").read()).hexdigest(),
   "rank1":frame["frame"][0],"rank100_downloads":frame["frame"][99]["downloads"],
   "rank15000":frame["frame"][-1],
   "library_in_frame":sum(1 for x in frame["frame"] if x["name"].startswith("library/"))},
 "counts":dict(Counter(r["category"] for r in rows)),
 "weighted":{c:weighted(lambda r,c=c:r["category"]==c) for c in CATS},
 "weighted_raw_amd64_only":weighted(lambda r:r["raw_amd64_only"]),
 "unweighted":{c:rate(sum(1 for r in ok if r["category"]==c),len(ok)) for c in CATS},
 "unweighted_raw_amd64_only":rate(sum(1 for r in ok if r["raw_amd64_only"]),len(ok)),
 "snapshot_sha256":hashlib.sha256(open(ROOT+"/data/snapshot.jsonl","rb").read()).hexdigest()}
# official split (constructive gradient disclosure)
for label,pred in [("official",lambda r:r["official"]),("community",lambda r:not r["official"])]:
    sub=[r for r in ok if pred(r)]
    summary.setdefault("official_split",{})[label]={
      "sample_n":len(sub),"counts":dict(Counter(r["category"] for r in sub)),
      "truly_unresolved_sample_pct":round(100*sum(1 for r in sub if r["category"]=="truly_unresolved")/len(sub),2) if sub else None,
      "has_arm64_latest_sample_pct":round(100*sum(1 for r in sub if r["category"]=="has_arm64_latest")/len(sub),2) if sub else None}
summary["weighted_composition_truly_unresolved"]={
 "estimated_frame_total":round(sum(POP[i]*(sum(1 for r in ok if r["item"]["stratum"]==i+1 and r["category"]=="truly_unresolved")/max(1,sum(1 for r in ok if r["item"]["stratum"]==i+1))) for i in range(4)),1),
 "by_official":_wcomp(lambda r:"official" if r["official"] else "community",tu),
 "by_pull_band":_wcomp(lambda r:pull_band(r["pull_count"]),tu),
 "by_repo_last_updated_year":_wcomp(year,tu),
 "by_amd64_size_band":_wcomp(lambda r:size_band(r["amd64_size"]),tu),
 "by_stratum":_wcomp(lambda r:str(r["item"]["stratum"]),tu)}
# no_latest / no_linux detail
summary["no_latest_tag_names"]=[r["item"]["name"] for r in ok if r["category"]=="no_latest_tag"]
summary["no_linux_amd64_detail"]=[{"name":r["item"]["name"],"rank":r["item"]["rank"],"platforms":r["platforms"]} for r in ok if r["category"]=="no_linux_amd64"]
summary["separate_tag_resolved_detail"]=[{"name":r["item"]["name"],"rank":r["item"]["rank"],"tags":r["separate_arm_tags"]} for r in ok if r["category"]=="separate_tag_resolved"]
# no_linux_amd64 split (R1 disclosure): empty/unknown platform metadata vs
# explicit non-amd64 platforms. Headline definition unchanged.
_nl=[r for r in ok if r["category"]=="no_linux_amd64"]
summary["no_linux_amd64_breakdown"]={
 "empty_platform_metadata":{"sample_k":sum(1 for r in _nl if not r["platforms"]),
   "share_of_category_sample_pct":round(100*sum(1 for r in _nl if not r["platforms"])/len(_nl),1) if _nl else None,
   "weighted":weighted(lambda r:r["category"]=="no_linux_amd64" and not r["platforms"]),
   "names":[{"name":r["item"]["name"],"rank":r["item"]["rank"]} for r in _nl if not r["platforms"]],
   "note":"latest images[] carry blank/unknown os or architecture (or no images), so platforms==[]; includes census-tier amazon/amazon-ecs-agent (rank 76). Not evidence of a windows/arm-only image."},
 "explicit_non_amd64_platforms":{"sample_k":sum(1 for r in _nl if r["platforms"]),
   "weighted":weighted(lambda r:r["category"]=="no_linux_amd64" and bool(r["platforms"])),
   "platform_counts":{"/".join(k):v for k,v in Counter(tuple(r["platforms"]) for r in _nl if r["platforms"]).items()},
   "note":"explicit platforms are mostly linux/arm/v7, linux/ppc64le, linux/s390x; exactly one windows/amd64 in sample"}}
# artefact concentration inside truly-unresolved (R1 audit follow-up):
# name-pattern counts only, not post-hoc deletions from the headline.
def _arch_split(r):
    ns,name=r["item"]["name"].split("/",1)
    return ns=="amd64" or name.startswith("amd64-")
summary["truly_unresolved_artefact_concentration"]={
 "resin_namespace":{"sample_k":sum(1 for r in tu if r["item"]["name"].startswith("resin/")),
   "names":[r["item"]["name"] for r in tu if r["item"]["name"].startswith("resin/")],
   "of_still_truncated":sum(1 for r in tu if r["tags_count"] and r["tags_searched"]<r["tags_count"] and r["item"]["name"].startswith("resin/")),
   "note":"historical Resin/balena device-image namespace; audit-flagged cases are device-targeted images whose latest metadata reads linux/amd64. Namespace membership alone does not prove every case is an artefact (e.g. qemux86), so no count is subtracted from the headline."},
 "arch_split_name_pattern":{"sample_k":sum(1 for r in tu if _arch_split(r)),
   "names":[r["item"]["name"] for r in tu if _arch_split(r)],
   "note":"amd64/* namespace or amd64-* repository name: per-architecture sibling repositories, amd64-only by construction"},
 "weighted_composition":_wcomp(lambda r:"resin_namespace" if r["item"]["name"].startswith("resin/") else ("arch_split_name_pattern" if _arch_split(r) else "other"),tu)}
summary["tag_search_truncation"]={
 "truly_unresolved_truncated":[{"name":r["item"]["name"],"tags_searched":r["tags_searched"],"tags_count":r["tags_count"]} for r in tu if r["tags_count"] and r["tags_searched"]<r["tags_count"]],
 "supplementary_oldest_search":{
   "initially_truncated_at_1000":28,
   "completed_by_oldest_1000":[{"name":r["item"]["name"],"rank":r["item"]["rank"],"tags_searched":r["tags_searched"],"tags_count":r["tags_count"],"final_category":r["category"]} for r in tu if r["tags_count"] and 1000<r["tags_count"]<=2000 and r["tags_searched"]==r["tags_count"]],
   "reclassified_by_supplement":0,
   "still_truncated":sum(1 for r in tu if r["tags_count"] and r["tags_searched"]<r["tags_count"]),
   "note":"28 truly-unresolved repositories had >1000 tags in the main fetch (SPEC Appendix A). Newest-1000 + oldest-1000 fully covered the 6 with 1000<tags_count<=2000 (listed; all remained truly_unresolved, 0 reclassified to separate_tag_resolved); the other 22 remain middle-truncated and are listed above. 28 = 6 completed + 22 still-truncated, reconciled from the final snapshot."},
 "note":"anonymous Hub pagination caps offset at 1000 (403 beyond); truncated cases additionally searched oldest-1000 (ordering=-last_updated); still-truncated listed"}
# frame downloads vs hub pull_count reconciliation
diffs=[abs(r["pull_count"]-r["item"]["downloads"])/r["item"]["downloads"] for r in ok if r["pull_count"] and r["item"]["downloads"]]
summary["reconciliation"]={"n":len(diffs),"median_rel_diff_pct":round(100*sorted(diffs)[len(diffs)//2],4) if diffs else None,
 "max_rel_diff_pct":round(100*max(diffs),3) if diffs else None}
_pilot=json.load(open(ROOT+"/data/pilot_results.json"))
summary["pilot"]={"n":len(_pilot),"seed":20261225,"counts":dict(Counter(x["category"] for x in _pilot)),
 "by_stratum":{str(s):dict(Counter(x["category"] for x in _pilot if x["item"]["stratum"]==s)) for s in range(1,5)}}
# audit selection (fixed seeds)
rng=random.Random(7602); audit_tu=rng.sample(tu,min(40,len(tu)))
sep=[r for r in ok if r["category"]=="separate_tag_resolved"]
rng2=random.Random(7603); audit_sep=sep if len(sep)<=40 else rng2.sample(sep,40)
json.dump({"truly_unresolved":[{"name":r["item"]["name"],"rank":r["item"]["rank"],"stratum":r["item"]["stratum"],"platforms":r["platforms"],"tags_searched":r["tags_searched"],"tags_count":r["tags_count"],"cache_file":r["cache_file"]} for r in audit_tu],
 "separate_tag_resolved":[{"name":r["item"]["name"],"rank":r["item"]["rank"],"tags":r["separate_arm_tags"],"cache_file":r["cache_file"]} for r in audit_sep]},
 open(ROOT+"/data/audit_cases.json","w"),indent=1)
summary["sensitivity_any_tag_arm64"]={
 "truly_unresolved_with_arm64_under_non_token_tag":[{"name":r["item"]["name"],"rank":r["item"]["rank"],"example_tags":r.get("any_arm64_tag_names",[])[:5],"count":r.get("any_arm64_tag_count")} for r in tu if r.get("any_arm64_tag_count")],
 "weighted_truly_unresolved_if_any_tag_counted":weighted(lambda r:r["category"]=="truly_unresolved" and not r.get("any_arm64_tag_count")),
 "note":"frozen definition requires an arm64/aarch64 name token for separate-tag resolution; version tags that are multi-arch while latest is amd64-only stay truly-unresolved in the headline and are bounded here"}
summary["repo_metadata_404"]={"n":sum(1 for r in rows if r["repo_status"]==404),
 "by_category":dict(Counter(r["category"] for r in rows if r["repo_status"]==404)),
 "names":[r["item"]["name"] for r in rows if r["repo_status"]==404],
 "note":"repository metadata endpoint 404 while tags endpoints may still answer; frame staleness, kept in categories by tag evidence"}
ma_path=ROOT+"/data/manual_audit.json"
if os.path.exists(ma_path): summary["manual_audit"]=json.load(open(ma_path))
json.dump(summary,open(ROOT+"/results/summary.json","w"),indent=1)
print(json.dumps(summary["counts"],indent=1))
for c in CATS+["raw"]:
    w=summary["weighted"][c] if c!="raw" else summary["weighted_raw_amd64_only"]
    print(c,w["pct"],w["ci95_fpc"],[(p["k"],p["n"],p["pct"]) for p in w["per_stratum"]])
print(summary["official_split"]); print("truncated TU",len(summary["tag_search_truncation"]["truly_unresolved_truncated"]))
