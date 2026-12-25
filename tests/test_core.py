from arm_gap.core import classify, raw_amd64_only, platforms, separate_arm_tags
def img(os_,arch,variant=None): return {"os":os_,"architecture":arch,"variant":variant}
def latest(*imgs): return {"name":"latest","images":list(imgs)}

def test_arm64_v8_variant_counts():
    c=classify(200,latest(img("linux","amd64"),img("linux","arm64","v8")),[])
    assert c["category"]=="has_arm64_latest" and "linux/arm64/v8" in c["platforms"]

def test_unknown_attestation_ignored():
    c=classify(200,latest(img("linux","amd64"),img("unknown","unknown"),img("unknown","unknown")),[])
    assert c["category"]=="truly_unresolved" and c["platforms"]==["linux/amd64"]

def test_windows_only_not_headline():
    c=classify(200,latest(img("windows","amd64")),[])
    assert c["category"]=="no_linux_amd64" and not raw_amd64_only(200,latest(img("windows","amd64")))

def test_arm_only_and_linux_arm32():
    assert classify(200,latest(img("linux","arm","v7")),[])["category"]=="no_linux_amd64"
    # linux/arm/v7 alongside amd64 does not resolve arm64
    assert classify(200,latest(img("linux","amd64"),img("linux","arm","v7")),[])["category"]=="truly_unresolved"

def test_no_latest_tag():
    assert classify(404,None,[])["category"]=="no_latest_tag"

def test_fetch_error():
    assert classify(500,None,[])["category"]=="fetch_error"
    assert classify(200,None,[])["category"]=="fetch_error"

def test_separate_tag_resolves_only_with_real_arm64_image():
    tags=[{"name":"latest-arm64","images":[img("linux","arm64","v8")]},
          {"name":"v1-aarch64","images":[img("linux","amd64")]},  # name lies
          {"name":"arm64","images":[img("unknown","unknown")]}]
    c=classify(200,latest(img("linux","amd64")),tags)
    assert c["category"]=="separate_tag_resolved" and c["separate_arm_tags"]==["latest-arm64"]

def test_separate_tag_token_boundaries():
    # 'warm64' / 'arm64foo' must not match; 'linux-arm64v8' must
    tags=[{"name":"warm64","images":[img("linux","arm64")]},
          {"name":"arm64foo","images":[img("linux","arm64")]},
          {"name":"1.0-linux-arm64v8","images":[img("linux","arm64")]}]
    assert separate_arm_tags(tags)==["1.0-linux-arm64v8"]

def test_raw_baseline():
    assert raw_amd64_only(200,latest(img("linux","amd64")))
    assert not raw_amd64_only(200,latest(img("linux","amd64"),img("linux","arm64")))
    assert not raw_amd64_only(404,None)

def test_platforms_dedup_sorted():
    assert platforms([img("linux","arm64","v8"),img("linux","amd64"),img("linux","amd64")])==["linux/amd64","linux/arm64/v8"]

def test_queried_tag_category_names_and_exclusion():
    # non-latest tag: category names must not claim "latest", and the
    # queried tag itself is excluded from separate-tag resolution
    c=classify(200,latest(img("linux","amd64"),img("linux","arm64")),[],queried_tag="v1.2")
    assert c["category"]=="has_arm64_in_queried_tag"
    assert classify(404,None,[],queried_tag="v1.2")["category"]=="no_queried_tag"
    tags=[{"name":"v1.2-arm64","images":[img("linux","arm64")]},
          {"name":"latest","images":[img("linux","arm64")]}]
    # queried tag is v1.2-arm64 itself: it cannot resolve itself, but a
    # plain "latest" arm64 tag is not a token tag either
    c=classify(200,latest(img("linux","amd64")),tags,queried_tag="v1.2-arm64")
    assert c["category"]=="truly_unresolved"
    assert separate_arm_tags(tags,exclude_tag="v1.2")==["v1.2-arm64"]

def test_empty_platform_metadata_is_no_linux_amd64():
    # blank architecture / empty images[] -> platforms [] (disclosed
    # empty-metadata subgroup of no_linux_amd64, never headline)
    c=classify(200,{"name":"latest","images":[{"os":"linux","architecture":""}]},[])
    assert c["category"]=="no_linux_amd64" and c["platforms"]==[]
    c=classify(200,{"name":"latest","images":[]},[])
    assert c["category"]=="no_linux_amd64" and c["platforms"]==[]
