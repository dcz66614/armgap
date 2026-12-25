# P076 ArmGap — SPEC FREEZE (frozen 2026-12-24, after pilot, before main fetch)

Supersedes the 2026-11-29 FeatureGranularity registration (Drive folder
1_6z3FDJWI6KtZfw5bR2hfrgnIOrmo9ur untouched) per 2026-12-24 strategy change
to a real-data measurement + lightweight triage CLI, as P073/P074/P075.

## Question
Among Docker Hub's most-downloaded public repositories, what share publish
no public linux/arm64 variant — neither in the `latest` tag nor under a
separate arm64/aarch64 tag? This measures a public variant gap only. It
does not claim an image is unusable on arm64 (emulation or self-building
may work), nor that no arm64 build exists under another name/registry.

## Frame
ecosyste.ms packages API, registry hub.docker.com, sort=downloads desc,
per_page=100, pages 1-150 => top 15,000 repositories by total downloads,
fetched 2026-12-24 (gzip; per-page sha256 in data/frame.json meta).
Frame is ecosyste.ms's download ranking, not Docker Hub's own ordering;
downloads are its `total` period values. 15,000 unique names, downloads
monotone non-increasing, rank 1 = stakater/reloader (24,217,847,641),
rank 15,000 = amd64/swipl (59,340), 177 library/* (official) names.

## Pilot (pre-freeze, disclosed)
n=48, 12 per stratum, seed 20261225, fetched 2026-12-24 before this freeze.
has_arm64_latest 23, truly_unresolved 15, no_latest_tag 9,
no_linux_amd64 1, separate_tag_resolved 0, fetch_error 0.
By stratum truly-unresolved: 1/12, 4/12, 5/12, 5/12. Non-degenerate;
Hub API reachable at <=2 req/s with no 429. Pilot tag search was capped
at 1,000 tags (2/15 truly-unresolved hit the cap); main fetch raises the
cap to 5,000 tags (50 pages x 100, ordering=last_updated) and records
truncation per row. Pilot rows are not part of the main sample estimate.

## Main sample (pre-registered)
n=550: census rank 1-100; simple random 150 each from 101-1000,
1001-5000, 5001-15000; seed 20261224. Headline is frame-weighted with
stratified finite-population-correction 95% CI; census stratum carries
no sampling error. Unweighted shares are secondary only.

## Data source per repository
Docker Hub API v2: GET repositories/<ns>/<name> (pull_count, star_count,
last_updated; official := namespace == "library", the API payload has no
is_official field), GET .../tags/latest (images[] os/architecture/variant),
and, only when latest is raw amd64-only, GET .../tags?page_size=100&
ordering=last_updated up to 50 pages (early stop on resolution).
Rate <=2 req/s (0.55s spacing); HTTP 429 stops the run immediately and is
recorded. Raw payloads cached in data/cache/ (repo descriptions dropped);
data/snapshot.jsonl rows carry the cache file sha256 for offline replay.

## Definitions (anti-inflation)
- raw amd64-only (baseline identity check): latest has linux/amd64 and no
  linux/arm64. unknown/unknown attestation entries ignored everywhere;
  linux/arm64/v8 counts as arm64; linux/arm/v7 does not.
- separate-tag resolution: a non-latest tag whose name contains an
  arm64/aarch64/arm64v8 token (word-boundary) AND whose images[] actually
  contain linux/arm64. Name-only matches do not resolve.
- truly_unresolved := raw amd64-only and no separate-tag resolution in
  the tags searched. This is the headline category.
- Separate categories, never folded into the headline: has_arm64_latest,
  separate_tag_resolved, no_latest_tag (404 on tags/latest),
  no_linux_amd64 (latest exists, no linux/amd64), fetch_error.
  [R1 disclosure, definition unchanged: no_linux_amd64 mixes explicit
  non-amd64 platforms with empty/unknown platform metadata; the split
  is reported in summary.json -- see Appendix B.]
- Percentages computed directly from k/n. Composition of
  truly-unresolved (official/community, pull bands, repo last_updated
  year, amd64 size bands, stratum) is frame-weighted (domain ratio
  estimator) in results/summary.json as the single source, sample n in
  brackets; no unweighted composition narrative. Mechanical/constructive
  gradients (e.g. official images are mostly multi-arch; no_latest_tag
  share) are split out and disclosed, not presented as behaviour.

## Manual audit
Random 40 truly-unresolved (seed fixed in analyze.py) checked case by case
against the full cached tag table / platform evidence; single annotator,
disclosed. [R1 correction: the original per-case reasons were programmatic
cached-payload rechecks, not independent manual judgement. The R1 revision
adds a genuine per-case semantic classification with case-specific notes;
see Appendix B.]
separate_tag_resolved: all if <=40, else random 40, same treatment.
Truncated tag searches among audited truly-unresolved get a full-tag
re-check at audit time if feasible within rate limits.

## Baseline honesty
The baseline is the Hub tags API field identity check (raw amd64-only),
stated as such. No docker/buildx on this VM, so no
`docker buildx imagetools inspect` reproduction is claimed; the CLI is
the same field check packaged for triage (exit 1 iff truly-unresolved,
2 fetch error/429, 0 otherwise).

## Amendments
Any post-freeze change goes in an appendix below with date and reason;
headline definitions above do not change after the main fetch starts.

## Appendix A (2026-12-24, post-main-fetch, definition unchanged)
Anonymous Docker Hub tags pagination caps the offset at 1,000: page 11
returns HTTP 403 "pagination offset too large for anonymous requests"
(verified live 2026-12-24 on weaveworks/scope). The frozen 5,000-tag cap
is therefore unattainable anonymously. Implementation corrected to the
attainable bound with strictly wider coverage: newest 1,000 tags
(ordering=last_updated) plus, for truncated unresolved repositories,
oldest 1,000 tags (ordering=-last_updated), deduplicated by tag name.
28 truly-unresolved repositories were truncated at 1,000 in the main
fetch and received the oldest-1,000 supplementary search before analysis;
any reclassification is reported in summary.json. Remaining truncation
(middle tags of very large tag tables, and arm tags without an
arm64/aarch64 name token) is a disclosed limitation, bounded by the
audit (Appendix B). Headline definitions unchanged.

## Appendix B (2026-12-24, R1 final-review revision; definitions unchanged)
The R1 reviewer found four defects; fixes are disclosure/CLI only, the
headline and frozen categories do not change:
1. no_linux_amd64 split: 14/31 sample cases (45.2% of the category,
   2.29% weighted) have empty/unknown platform metadata (platforms==[]),
   including census-tier amazon/amazon-ecs-agent (rank 76); 17/31
   (5.55% weighted) have explicit non-amd64 platforms (only one
   windows/amd64). summary.json: no_linux_amd64_breakdown. The earlier
   "(windows-only, arm-only, 386-only, ...)" gloss was wrong and is
   corrected everywhere.
2. Audit relabelled honestly: original reasons = programmatic cached-
   payload recheck. Revision agent read all 40 cases individually:
   32 ordinary amd64-only, 2 arch-split sibling repositories, 4
   historical Resin device images, 1 any-tag, 1 armhf-only
   (semantic_class + manual_note per case in summary.json). Whole-sample
   name patterns: resin/* 16/145 truly-unresolved, arch-split 4/145;
   disclosed in summary.json, not subtracted post hoc.
3. CLI fixes: image:tag honoured (was silently dropped to latest);
   conflicting --tag / digest = explicit error; non-latest queries use
   has_arm64_in_queried_tag / no_queried_tag and exclude the queried tag
   from separate-tag resolution; tag-search HTTP failure = fetch_error
   exit 2 with tags_truncated/tags_error_status/tags_pagination_capped
   in --json (pagination cap itself is disclosed truncation, not error).
   Repository+tag both 404: CLI fetch_error/exit 2 vs measurement
   no_latest_tag (20/130) -- deliberate, disclosed difference (named-repo
   typo vs known-stale frame entries); JSON carries both readings.
4. Citations/docs: Docker multi-platform reference corrected to the
   official docs.docker.com URL (was a third-party mirror); NOVELTY
   5,000-tag cap corrected to the attained newest+oldest 2,000-tag
   search; Lin et al. 2020 link/figures corrected; composition text now
   includes unknown pull band 0.22% (n=2); Figure 1 labels re-placed and
   caption notes the omitted no_linux_amd64 line; summary.json records
   the 28 = 6 completed (0 reclassified) + 22 still-truncated account.
