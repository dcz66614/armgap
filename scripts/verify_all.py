import json,os,sys,hashlib
from collections import Counter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=json.load(open(ROOT+"/results/summary.json"))
rows=[json.loads(l) for l in open(ROOT+"/data/snapshot.jsonl")]
errs=[]
def chk(cond,msg):
    if not cond: errs.append(msg)
chk(len(rows)==550,"n!=550")
chk(dict(Counter(r["category"] for r in rows))==s["counts"],"counts mismatch")
chk(sum(s["counts"].values())==550,"counts not closed")
chk(s["snapshot_sha256"]==hashlib.sha256(open(ROOT+"/data/snapshot.jsonl","rb").read()).hexdigest(),"snapshot sha drift")
# weighted headline recomputed independently
POP=[100,900,4000,10000]; ok=[r for r in rows if r["category"]!="fetch_error"]
for cat in ["truly_unresolved","has_arm64_latest","no_latest_tag","separate_tag_resolved","no_linux_amd64"]:
    est=sum(POP[i]/15000*sum(1 for r in ok if r["item"]["stratum"]==i+1 and r["category"]==cat)/sum(1 for r in ok if r["item"]["stratum"]==i+1) for i in range(4))
    chk(abs(100*est-s["weighted"][cat]["pct"])<0.011,f"weighted recompute {cat}")
    for p in s["weighted"][cat]["per_stratum"]:
        chk(abs(p["pct"]-round(100*p["k"]/p["n"],2))<0.011,f"stratum pct {cat} {p}")
# weighted composition closes to 100
for dim,comp in s["weighted_composition_truly_unresolved"].items():
    if dim=="estimated_frame_total": continue
    tot=sum(v["weighted_share_pct"] for v in comp.values())
    chk(abs(tot-100)<0.6,f"composition {dim} sums {tot}")
    chk(sum(v["sample_k"] for v in comp.values())==s["counts"]["truly_unresolved"],f"composition {dim} sample_k")
# audit
ma=s.get("manual_audit",{})
chk(len(ma.get("truly_unresolved",{}).get("cases",[]))==min(40,s["counts"]["truly_unresolved"]),"audit TU n")
chk(all(c.get("reason") for c in ma["truly_unresolved"]["cases"]),"audit reasons empty")
chk(len({c["reason"] for c in ma["truly_unresolved"]["cases"]})==len(ma["truly_unresolved"]["cases"]),"audit reasons not distinct")
# docs carry headline (1dp) and no stale pilot-as-headline phrasing
head=f"{s['weighted']['truly_unresolved']['pct']:.1f}"
for f in ["README.md","RESULTS_SUMMARY.md","paper/paper.tex","handoff/final-review-r2/BRIEF.md"]:
    p=os.path.join(ROOT,f)
    if not os.path.exists(p): errs.append(f"missing {f}"); continue
    t=open(p).read()
    chk(head in t,f"headline {head} missing in {f}")
# R1-revision disclosures must stay in the single source
bd=s.get("no_linux_amd64_breakdown",{})
chk(bd.get("empty_platform_metadata",{}).get("sample_k")==14,"empty-platform split !=14")
chk(bd.get("explicit_non_amd64_platforms",{}).get("sample_k")==17,"explicit split !=17")
chk(abs(bd["empty_platform_metadata"]["weighted"]["pct"]+bd["explicit_non_amd64_platforms"]["weighted"]["pct"]-s["weighted"]["no_linux_amd64"]["pct"])<0.02,"no_linux split weighted does not close")
sup=s.get("tag_search_truncation",{}).get("supplementary_oldest_search",{})
chk(sup.get("initially_truncated_at_1000")==28 and len(sup.get("completed_by_oldest_1000",[]))==6
    and sup.get("still_truncated")==22 and sup.get("reclassified_by_supplement")==0,"28=6+22 truncation record broken")
chk(all(c.get("manual_note") and c.get("semantic_class") for c in ma["truly_unresolved"]["cases"]),"audit semantic notes missing")
chk(len({c["manual_note"] for c in ma["truly_unresolved"]["cases"]})==40,"audit manual notes not distinct")
chk(ma.get("artefact_flagged")==6,"audit artefact count !=6")
ac=s.get("truly_unresolved_artefact_concentration",{})
chk(ac.get("resin_namespace",{}).get("sample_k")==16 and ac.get("arch_split_name_pattern",{}).get("sample_k")==4,"artefact concentration counts")
for f,needle in [("paper/paper.tex","docs.docker.com/build/building/multi-platform"),
                 ("research/NOVELTY_REVIEW.md","2,000-tag"),
                 ("RESULTS_SUMMARY.md","empty platform metadata")]:
    chk(needle in open(os.path.join(ROOT,f)).read(),f"R1 fix missing in {f}: {needle}")
chk("docs.docker.golang.club" not in open(ROOT+"/paper/paper.tex").read(),"mirror citation still in paper")
chk(os.path.exists(ROOT+"/paper/paper.pdf"),"pdf missing")
if errs:
    print("FAIL",errs); sys.exit(1)
print("verify_all PASS headline",s["weighted"]["truly_unresolved"])
