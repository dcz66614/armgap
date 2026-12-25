"""arm-gap CLI. Exit 1 iff truly-unresolved, 2 on fetch error, 0 otherwise.

Deliberate, disclosed difference from the frozen measurement: if both the
repository metadata and the queried tag return 404, the CLI reports
fetch_error / exit 2 (the user named a repository that does not exist --
most likely a typo). In the P076 frame measurement the same evidence is
kept as no_latest_tag (20 of 130 such cases), because frame entries are
known-stale and categories there follow tag evidence; see SPEC_FREEZE.md
Appendix B. The JSON output carries both readings.
"""
import argparse, json, sys
from .core import classify, raw_amd64_only
from .fetch import fetch_repo, parse_image, RateLimited

def main(argv=None, fetcher=fetch_repo):
    ap=argparse.ArgumentParser(prog="arm-gap",description="Check whether a Docker Hub image publishes a linux/arm64 variant (queried tag, then separate arm64/aarch64 tags).")
    ap.add_argument("image",help="e.g. nginx, nginx:1.25 or grafana/grafana")
    ap.add_argument("--tag",default=None,help="tag to check (default: tag from the image reference, else latest)")
    ap.add_argument("--json",action="store_true")
    a=ap.parse_args(argv)
    try:
        ns,name,image_tag=parse_image(a.image)
    except ValueError as e:
        ap.error(str(e))  # exits 2; never silently falls back to latest
    if a.tag and image_tag and a.tag!=image_tag:
        ap.error(f"conflicting tags: image reference has :{image_tag}, --tag says {a.tag}")
    tag=a.tag or image_tag or "latest"
    try:
        rec=fetcher(ns,name,tag=tag)
    except RateLimited:
        print("error: Docker Hub rate limit (429); stopped",file=sys.stderr); return 2
    except Exception as e:
        print(f"error: fetch failed: {e}",file=sys.stderr); return 2
    if rec["repo_status"]==404 and rec["latest_status"]==404:
        result={"image":f"{ns}/{name}","tag":tag,"category":"fetch_error",
                "detail":"repository not found (CLI reading; in the P076 frame "
                         "measurement this evidence is categorised no_latest_tag)",
                "measurement_category":"no_latest_tag" if tag=="latest" else "no_queried_tag"}
        print(json.dumps(result,indent=1) if a.json else f"{ns}/{name}:{tag} fetch_error (repository not found)")
        return 2
    c=classify(rec["latest_status"],rec["latest"],rec["tags"],queried_tag=tag)
    tags_error=rec.get("tags_error_status")
    truncated=bool(rec.get("tags_truncated",
                    rec.get("tags_count") and len(rec["tags"])<rec["tags_count"]))
    # A failed tag search must not masquerade as "no separate arm tag":
    # unresolved + tag-search error = fetch_error / exit 2. The known
    # anonymous pagination cap is not an error; it is reported as
    # tags_truncated / tags_pagination_capped instead.
    if c["category"]=="truly_unresolved" and tags_error is not None:
        c={**c,"category":"fetch_error",
           "detail":f"tag search failed with HTTP {tags_error}; separate-tag resolution unknown"}
    result={"image":f"{ns}/{name}","tag":tag,**c,
            "raw_amd64_only":raw_amd64_only(rec["latest_status"],rec["latest"]),
            "tags_searched":len(rec["tags"]),"tags_count":rec.get("tags_count"),
            "tags_truncated":truncated,"tags_error_status":tags_error,
            "tags_pagination_capped":bool(rec.get("tags_pagination_capped"))}
    if a.json: print(json.dumps(result,indent=1))
    else:
        print(f"{ns}/{name}:{tag} {c['category']} platforms={','.join(c['platforms']) or '-'}"
              +(f" separate={','.join(c['separate_arm_tags'])}" if c["separate_arm_tags"] else "")
              +(f" (tag search truncated: {len(rec['tags'])}/{rec.get('tags_count')})" if truncated else ""))
    if c["category"]=="truly_unresolved": return 1
    if c["category"]=="fetch_error": return 2
    return 0
if __name__=="__main__": sys.exit(main())
