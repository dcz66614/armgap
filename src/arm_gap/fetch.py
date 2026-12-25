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

_TAG_RE=re.compile(r"^[\w][\w.\-]{0,127}$")
def parse_image(image):
    """Parse [docker.io/][namespace/]name[:tag] -> (namespace, name, tag|None).
    The tag is returned, never silently dropped (R1 fix: `arm-gap nginx:1.25`
    used to query nginx:latest). Digest references (name@sha256:...) raise
    ValueError -- this tool checks tags, not digests."""
    image=image.strip().removeprefix("docker.io/").removeprefix("index.docker.io/")
    if "@" in image:
        raise ValueError("digest references are not supported; pass a tag, e.g. nginx:1.25")
    tag=None
    last=image.rsplit("/",1)[-1]
    if ":" in last:
        image,tag=image.rsplit(":",1)
        if not _TAG_RE.match(tag):
            raise ValueError(f"invalid tag {tag!r}")
    if "/" not in image: return "library", image, tag
    ns,name=image.split("/",1); return ns,name,tag

def split_image(image):
    """(namespace, name) only; kept for the measurement scripts, which always
    query `latest`. CLI code must use parse_image so a :tag is honoured."""
    ns,name,_tag=parse_image(image); return ns,name

def fetch_repo(ns,name,tag="latest",max_tag_pages=10):
    """Fetch repo metadata, the tag, and (only if needed for separate-tag
    resolution) tag pages. Returns dict with raw payloads + statuses."""
    out={"namespace":ns,"name":name,"tag":tag}
    st,meta,_=get_json(f"{BASE}/{ns}/{name}")
    out["repo_status"]=st; out["repo"]=meta
    st,latest,_=get_json(f"{BASE}/{ns}/{name}/tags/{tag}")
    out["latest_status"]=st; out["latest"]=latest
    out["tags"]=[]; out["tags_count"]=None; out["tags_pages_fetched"]=0
    out["tags_error_status"]=None; out["tags_pagination_capped"]=False
    from .core import raw_amd64_only
    if raw_amd64_only(st,latest):
        url=f"{BASE}/{ns}/{name}/tags?page_size=100&ordering=last_updated"
        for _ in range(max_tag_pages):
            if not url: break
            st2,page,_=get_json(url)
            if st2!=200 or not page:
                # 403 after 10 pages is the known anonymous offset cap, not
                # a fetch failure; anything else is a real tag-search error
                # the caller must not silently treat as "no separate tag".
                if st2==403 and out["tags_pages_fetched"]>=10:
                    out["tags_pagination_capped"]=True
                else:
                    out["tags_error_status"]=st2
                break
            out["tags_count"]=page.get("count")
            out["tags"].extend(page.get("results") or [])
            out["tags_pages_fetched"]+=1
            url=page.get("next")
            # stop early once a resolving separate tag is seen
            from .core import separate_arm_tags
            if separate_arm_tags(out["tags"],exclude_tag=tag): break
        else:
            # Loop exhausted max_tag_pages without break: at the default
            # 10 pages x 100 the next request would cross the anonymous
            # offset-1000 cap, so record capped now instead of leaving it
            # False because page 11 (and its 403) is never requested
            # (R2 close-out fix).
            if url and out["tags_pages_fetched"]>=10:
                out["tags_pagination_capped"]=True
        # Anonymous Hub pagination caps offset at 1000 (403 beyond, verified
        # 2026-12-24). If truncated and unresolved, also search oldest 1000.
        from .core import separate_arm_tags
        if (out["tags_count"] and len(out["tags"])<out["tags_count"]
                and not separate_arm_tags(out["tags"],exclude_tag=tag)):
            seen={t.get("name") for t in out["tags"]}
            pages_before_oldest=out["tags_pages_fetched"]
            url=f"{BASE}/{ns}/{name}/tags?page_size=100&ordering=-last_updated"
            for _ in range(max_tag_pages):
                if not url: break
                st2,page,_=get_json(url)
                if st2!=200 or not page:
                    if st2==403 and out["tags_pages_fetched"]>=20:
                        out["tags_pagination_capped"]=True
                    elif out["tags_error_status"] is None:
                        out["tags_error_status"]=st2
                    break
                for t in page.get("results") or []:
                    if t.get("name") not in seen:
                        out["tags"].append(t); seen.add(t.get("name"))
                out["tags_pages_fetched"]+=1
                url=page.get("next")
                if separate_arm_tags(out["tags"],exclude_tag=tag): break
            else:
                # Same offset-cap reasoning as the newest-first loop.
                if url and out["tags_pages_fetched"]-pages_before_oldest>=10:
                    out["tags_pagination_capped"]=True
    out["tags_truncated"]=bool(out["tags_count"] and len(out["tags"])<out["tags_count"])
    return out
