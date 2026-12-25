"""Docker Hub API v2 fetching, rate-limited to <=2 req/s, 429 = hard stop."""
import json, re, time
try:
    import requests
except ImportError:  # pragma: no cover
    requests=None
import urllib.request, urllib.error, gzip

BASE="https://hub.docker.com/v2/repositories"
class RateLimited(Exception): pass
_last=[0.0]
def _throttle(min_interval=0.55):
    wait=_last[0]+min_interval-time.monotonic()
    if wait>0: time.sleep(wait)
    _last[0]=time.monotonic()

def get_json(url, retries=4):
    """Return (status, parsed_json_or_None, raw_bytes). 429 raises RateLimited."""
    last_exc=None
    for attempt in range(retries):
        _throttle()
        try:
            if requests is not None:
                r=requests.get(url,headers={"User-Agent":"ArmGap-research/0.1"},timeout=60)
                status,raw=r.status_code,r.content
            else:
                req=urllib.request.Request(url,headers={"User-Agent":"ArmGap-research/0.1","Accept-Encoding":"gzip"})
                try:
                    with urllib.request.urlopen(req,timeout=60) as resp:
                        status,raw=resp.status,resp.read()
                        if resp.headers.get("Content-Encoding")=="gzip": raw=gzip.decompress(raw)
                except urllib.error.HTTPError as e:
                    status,raw=e.code,e.read()
            if status==429: raise RateLimited(url)
            if status>=500 and attempt<retries-1:
                time.sleep(2*(attempt+1)); continue
            try: return status, json.loads(raw), raw
            except Exception: return status, None, raw
        except RateLimited: raise
        except Exception as e:
            last_exc=e; time.sleep(2*(attempt+1))
    raise ConnectionError(f"fetch failed after {retries} tries: {url}: {last_exc}")

def split_image(image):
    image=image.strip().removeprefix("docker.io/").removeprefix("index.docker.io/")
    if ":" in image.rsplit("/",1)[-1]: image=image.rsplit(":",1)[0]
    if "/" not in image: return "library", image
    ns,name=image.split("/",1); return ns,name

def fetch_repo(ns,name,tag="latest",max_tag_pages=10):
    """Fetch repo metadata, the tag, and (only if needed for separate-tag
    resolution) tag pages. Returns dict with raw payloads + statuses."""
    out={"namespace":ns,"name":name,"tag":tag}
    st,meta,_=get_json(f"{BASE}/{ns}/{name}")
    out["repo_status"]=st; out["repo"]=meta
    st,latest,_=get_json(f"{BASE}/{ns}/{name}/tags/{tag}")
    out["latest_status"]=st; out["latest"]=latest
    out["tags"]=[]; out["tags_count"]=None; out["tags_pages_fetched"]=0
    from .core import raw_amd64_only
    if raw_amd64_only(st,latest):
        url=f"{BASE}/{ns}/{name}/tags?page_size=100&ordering=last_updated"
        for _ in range(max_tag_pages):
            if not url: break
            st2,page,_=get_json(url)
            if st2!=200 or not page:
                out["tags_error_status"]=st2; break
            out["tags_count"]=page.get("count")
            out["tags"].extend(page.get("results") or [])
            out["tags_pages_fetched"]+=1
            url=page.get("next")
            # stop early once a resolving separate tag is seen
            from .core import separate_arm_tags
            if separate_arm_tags(out["tags"]): break
        # Anonymous Hub pagination caps offset at 1000 (403 beyond, verified
        # 2026-12-24). If truncated and unresolved, also search oldest 1000.
        from .core import separate_arm_tags
        if (out["tags_count"] and len(out["tags"])<out["tags_count"]
                and not separate_arm_tags(out["tags"])):
            seen={t.get("name") for t in out["tags"]}
            url=f"{BASE}/{ns}/{name}/tags?page_size=100&ordering=-last_updated"
            for _ in range(max_tag_pages):
                if not url: break
                st2,page,_=get_json(url)
                if st2!=200 or not page: break
                for t in page.get("results") or []:
                    if t.get("name") not in seen:
                        out["tags"].append(t); seen.add(t.get("name"))
                out["tags_pages_fetched"]+=1
                url=page.get("next")
                if separate_arm_tags(out["tags"]): break
    return out
