"""arm-gap CLI. Exit 1 iff truly-unresolved, 2 on fetch error, 0 otherwise."""
import argparse, json, sys
from .core import classify, raw_amd64_only
from .fetch import fetch_repo, split_image, RateLimited

def main(argv=None, fetcher=fetch_repo):
    ap=argparse.ArgumentParser(prog="arm-gap",description="Check whether a Docker Hub image publishes a linux/arm64 variant (latest tag, then separate arm64/aarch64 tags).")
    ap.add_argument("image",help="e.g. nginx or grafana/grafana")
    ap.add_argument("--tag",default="latest")
    ap.add_argument("--json",action="store_true")
    a=ap.parse_args(argv)
    ns,name=split_image(a.image)
    try:
        rec=fetcher(ns,name,tag=a.tag)
    except RateLimited:
        print("error: Docker Hub rate limit (429); stopped",file=sys.stderr); return 2
    except Exception as e:
        print(f"error: fetch failed: {e}",file=sys.stderr); return 2
    if rec["repo_status"]==404 and rec["latest_status"]==404:
        result={"image":f"{ns}/{name}","category":"fetch_error","detail":"repository not found"}
        print(json.dumps(result) if a.json else f"{ns}/{name}: fetch_error (repository not found)")
        return 2
    c=classify(rec["latest_status"],rec["latest"],rec["tags"])
    result={"image":f"{ns}/{name}","tag":a.tag,**c,
            "raw_amd64_only":raw_amd64_only(rec["latest_status"],rec["latest"]),
            "tags_searched":len(rec["tags"]),"tags_count":rec.get("tags_count")}
    if a.json: print(json.dumps(result,indent=1))
    else:
        print(f"{ns}/{name}:{a.tag} {c['category']} platforms={','.join(c['platforms']) or '-'}"
              +(f" separate={','.join(c['separate_arm_tags'])}" if c["separate_arm_tags"] else ""))
    if c["category"]=="truly_unresolved": return 1
    if c["category"]=="fetch_error": return 2
    return 0
if __name__=="__main__": sys.exit(main())
