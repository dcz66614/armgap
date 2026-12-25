"""Classification core: public linux/arm64 variant gap on Docker Hub.

Categories (mutually exclusive):
- has_arm64_latest: latest tag has linux/arm64 (any variant, e.g. v8)
- separate_tag_resolved: latest has linux/amd64, no linux/arm64, but a
  separate tag whose name carries an arm64/aarch64 token has linux/arm64
- truly_unresolved: latest has linux/amd64, no linux/arm64, no separate-tag
  resolution in the tags searched
- no_latest_tag: no `latest` tag (HTTP 404 on tags/latest)
- no_linux_amd64: latest exists but has no linux/amd64 variant --
  never in the headline. This category mixes (a) explicit non-amd64
  platforms (e.g. linux/arm/v7, linux/ppc64le, windows/amd64) and
  (b) empty/unknown platform metadata (platforms == [] after ignoring
  blank/unknown os/architecture entries); summary.json splits the two
  (R1 revision disclosure, headline definition unchanged)
- fetch_error: transport/HTTP failure other than a clean 404 on latest
unknown/unknown attestation entries are ignored throughout.
"""
import re
ARM_TOKEN = re.compile(r"(?<![a-z0-9])(arm64v8|arm64|aarch64)(?![a-z0-9])", re.I)

def platforms(images):
    out=[]
    for im in images or []:
        os_,arch=(im.get("os") or "").lower(),(im.get("architecture") or "").lower()
        if os_=="unknown" or arch=="unknown" or not os_ or not arch: continue
        v=im.get("variant")
        out.append(f"{os_}/{arch}"+(f"/{v}" if v else ""))
    return sorted(set(out))

def has(images,os_,arch):
    return any((im.get("os") or "").lower()==os_ and (im.get("architecture") or "").lower()==arch
               for im in images or [])

def separate_arm_tags(tags, exclude_tag="latest"):
    """tags: list of tag dicts (name, images). Return names that both carry an
    arm64/aarch64 name token and actually contain a linux/arm64 image.
    The queried tag itself is excluded (default "latest", the frozen
    measurement definition; the CLI passes its --tag value)."""
    out=[]
    for t in tags or []:
        name=t.get("name") or ""
        if name==exclude_tag: continue
        if ARM_TOKEN.search(name) and has(t.get("images"),"linux","arm64"):
            out.append(name)
    return sorted(set(out))

def classify(latest_status, latest, tags, queried_tag="latest"):
    """latest_status: HTTP status for the queried tag; latest: parsed JSON
    or None; tags: tag dicts searched for separate-tag resolution ([] ok).
    queried_tag defaults to "latest" (frozen measurement categories
    has_arm64_latest / no_latest_tag); for any other tag the category
    names say so (has_arm64_in_queried_tag / no_queried_tag) instead of
    silently reusing the latest-tag names."""
    if latest_status==404:
        cat="no_latest_tag" if queried_tag=="latest" else "no_queried_tag"
        return {"category":cat,"platforms":[],"separate_arm_tags":[]}
    if latest_status!=200 or latest is None:
        return {"category":"fetch_error","platforms":[],"separate_arm_tags":[]}
    images=latest.get("images") or []
    plats=platforms(images)
    if has(images,"linux","arm64"):
        cat="has_arm64_latest" if queried_tag=="latest" else "has_arm64_in_queried_tag"
        return {"category":cat,"platforms":plats,"separate_arm_tags":[]}
    if not has(images,"linux","amd64"):
        return {"category":"no_linux_amd64","platforms":plats,"separate_arm_tags":[]}
    sep=separate_arm_tags(tags,exclude_tag=queried_tag)
    cat="separate_tag_resolved" if sep else "truly_unresolved"
    return {"category":cat,"platforms":plats,"separate_arm_tags":sep}

def raw_amd64_only(latest_status, latest):
    """Baseline identity check: latest has linux/amd64 and no linux/arm64,
    before any separate-tag resolution."""
    if latest_status!=200 or not latest: return False
    images=latest.get("images") or []
    return has(images,"linux","amd64") and not has(images,"linux","arm64")
