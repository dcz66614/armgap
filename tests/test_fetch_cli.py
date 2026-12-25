import json
from arm_gap.cli import main
from arm_gap.fetch import split_image, parse_image, RateLimited
def img(os_,arch,variant=None): return {"os":os_,"architecture":arch,"variant":variant}
def rec(latest_status=200,images=(),tags=(),repo_status=200,**kw):
    r={"repo_status":repo_status,"repo":{},"latest_status":latest_status,
            "latest":{"name":"latest","images":list(images)} if latest_status==200 else None,
            "tags":list(tags),"tags_count":len(tags),"tags_pages_fetched":1,
            "tags_error_status":None,"tags_pagination_capped":False,"tags_truncated":False}
    r.update(kw); return r
def test_split_image():
    assert split_image("nginx")==("library","nginx")
    assert split_image("grafana/grafana")==("grafana","grafana")
    assert split_image("docker.io/library/nginx:latest")==("library","nginx")
def test_exit_codes(capsys):
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(images=[img("linux","amd64"),img("linux","arm64")]))==0
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(images=[img("linux","amd64")]))==1
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(latest_status=404))==0
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(images=[img("windows","amd64")]))==0
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(latest_status=500))==2
    sep=[{"name":"latest-aarch64","images":[img("linux","arm64")]}]
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(images=[img("linux","amd64")],tags=sep))==0
def test_429_exit2():
    def boom(ns,n,tag="latest"): raise RateLimited("429")
    assert main(["x/y"],fetcher=boom)==2
def test_repo_not_found_exit2():
    assert main(["x/y"],fetcher=lambda ns,n,tag="latest":rec(latest_status=404,repo_status=404))==2
def test_json_output(capsys):
    main(["x/y","--json"],fetcher=lambda ns,n,tag="latest":rec(images=[img("linux","amd64")]))
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="truly_unresolved" and out["raw_amd64_only"] is True


def test_parse_image_tag_honoured_not_dropped(capsys):
    assert parse_image("nginx:1.25")==("library","nginx","1.25")
    assert parse_image("grafana/grafana")==("grafana","grafana",None)
    seen={}
    def fetcher(ns,n,tag="latest"):
        seen["tag"]=tag; return rec(images=[img("linux","amd64"),img("linux","arm64")])
    assert main(["nginx:1.25"],fetcher=fetcher)==0 and seen["tag"]=="1.25"
    assert main(["nginx","--tag","1.27"],fetcher=fetcher)==0 and seen["tag"]=="1.27"
    # conflicting tags and digests are explicit errors (exit 2), never latest
    for argv in (["nginx:1.25","--tag","1.27"],["nginx@sha256:abc"]):
        try:
            main(argv,fetcher=fetcher); assert False, argv
        except SystemExit as e:
            assert e.code==2

def test_non_latest_tag_categories(capsys):
    main(["x/y:v1.2","--json"],fetcher=lambda ns,n,tag="latest":rec(images=[img("linux","amd64"),img("linux","arm64")]))
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="has_arm64_in_queried_tag" and out["tag"]=="v1.2"
    main(["x/y","--tag","v9","--json"],fetcher=lambda ns,n,tag="latest":rec(latest_status=404))
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="no_queried_tag"

def test_tags_error_exit2_and_json_fields(capsys):
    # tag-search failure + unresolved must be fetch_error/exit 2, not exit 1
    bad=lambda ns,n,tag="latest":rec(images=[img("linux","amd64")],tags_error_status=500,
                                     tags_count=5000,tags_truncated=True)
    assert main(["x/y","--json"],fetcher=bad)==2
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="fetch_error" and out["tags_error_status"]==500
    assert out["tags_truncated"] is True
    # pagination cap alone is disclosed truncation, still exit 1
    capped=lambda ns,n,tag="latest":rec(images=[img("linux","amd64")],tags_count=5000,
                                        tags_truncated=True,tags_pagination_capped=True)
    assert main(["x/y","--json"],fetcher=capped)==1
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="truly_unresolved" and out["tags_truncated"] is True
    assert out["tags_pagination_capped"] is True and out["tags_error_status"] is None

def test_repo_not_found_json_discloses_measurement_reading(capsys):
    assert main(["x/y","--json"],fetcher=lambda ns,n,tag="latest":rec(latest_status=404,repo_status=404))==2
    out=json.loads(capsys.readouterr().out)
    assert out["category"]=="fetch_error" and out["measurement_category"]=="no_latest_tag"

def test_pagination_capped_set_at_default_page_limit(monkeypatch):
    # R2 close-out: with default max_tag_pages=10 both directions stop
    # before requesting page 11, so capped must be set from the exhausted
    # loop + remaining next URL, not from a 403 that never happens.
    import arm_gap.fetch as fetch
    calls=[]
    def fake_get_json(url,retries=4):
        calls.append(url)
        if "/tags/latest" in url:
            return 200,{"name":"latest","images":[img("linux","amd64")]},b""
        if "/tags?" in url:
            page={"count":5000,"next":url+"&page=next",
                  "results":[{"name":f"t{len(calls)}-{i}","images":[img("linux","amd64")]}
                             for i in range(100)]}
            return 200,page,b""
        return 200,{},b""
    monkeypatch.setattr(fetch,"get_json",fake_get_json)
    out=fetch.fetch_repo("x","y")
    assert out["tags_pages_fetched"]==20
    assert out["tags_truncated"] is True
    assert out["tags_pagination_capped"] is True
    assert out["tags_error_status"] is None
