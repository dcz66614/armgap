# P076 ArmGap — Final review R2 brief (response to R1 REVISE)

请独立思考，不要迎合作者：逐条核对附件中的数字与定义，发现问题请
直接指出，不要因为结论看起来合理就放行。This is R2 in the same
conversation as R1 (REVISE, 2026-12-24); headline and frozen
definitions are unchanged (truly-unresolved 36.7% (36.67%) frame-weighted,
FPC 95% CI 31.09-42.25%, n=550, counts 242/145/130/31/2).

## Coverage statement
10 attachments: paper.pdf / paper.tex, RESULTS_SUMMARY.md,
summary.json (single source of numbers, now including
no_linux_amd64_breakdown, supplementary_oldest_search account,
artefact concentration, and per-case semantic audit notes),
SPEC_FREEZE.md (Appendix B records this revision), NOVELTY_REVIEW.md,
UNIT_TEST_REPORT.md (21 tests), and src core.py / cli.py / fetch.py.
tests/, analyze.py and verify_all.py are in the release zip / Drive
folder, not attached; if you cannot read an attachment, say so
explicitly instead of assuming its contents.

## R1 four required fixes — what was done
1. no_linux_amd64 split/disclosed: empty/unknown platform metadata
   14/31 sample (45.2% of category, 2.29% weighted, CI 0.65-3.93%,
   incl. census-tier amazon/amazon-ecs-agent rank 76) vs explicit
   non-amd64 platforms 17/31 (5.55% weighted; linux/arm/v7 x7,
   ppc64le x5, s390x x3, windows/amd64 x1, linux/386 x1). The wrong
   "(windows-only, arm-only, 386-only, ...)" gloss is corrected in
   paper, SPEC, core.py docstring and RESULTS_SUMMARY.
2. Audit honesty: original reasons relabelled programmatic
   cached-payload recheck everywhere. All 40 cases then read
   individually and semantically classified (single annotator):
   32 ordinary amd64-only, 2 arch-split sibling repos (amd64/httpd,
   homeassistant/amd64-addon-duckdns), 4 historical Resin device
   images (incl. resin/generic-aarch64-node), 1 any-tag
   (cloudforet/console), 1 armhf-only (v2tec/watchtower); per-case
   manual_note in summary.json. Whole sample: resin/* 16/145
   truly-unresolved (17.21% of weighted TU set, 12/22
   still-truncated), arch-split name pattern 4/145 (4.12% weighted).
   Disclosed, not subtracted; headline is an API-field gap.
3. CLI four bugs fixed + tested (21 tests): image:tag honoured,
   never silently latest (conflicting --tag / digest = explicit
   error exit 2); repo+tag 404 = CLI fetch_error vs measurement
   no_latest_tag (20/130) deliberate disclosed difference, JSON
   carries both readings; --tag non-latest uses
   has_arm64_in_queried_tag / no_queried_tag and excludes the
   queried tag from separate-tag resolution; tag-search HTTP
   failure = fetch_error exit 2, --json exposes tags_truncated /
   tags_error_status / tags_pagination_capped (pagination cap alone
   is disclosed truncation, exit 1).
4. Docs/citations: Docker multi-platform ref now official
   https://docs.docker.com/build/building/multi-platform/ ;
   NOVELTY 5,000-tag cap corrected to attained newest+oldest
   2,000-tag search; Lin et al. 2020 canonical PDF + 378,615 =
   associated git repos + Fig.6 architecture-over-time noted;
   summary.json records 28 initially truncated = 6 completed by
   oldest-1000 (named, all remained truly-unresolved, 0
   reclassified) + 22 still-truncated; composition text includes
   unknown pull band 0.22% (n=2, sample n sums to 145); Figure 1
   labels re-placed (visually checked) and caption notes omitted
   no_linux_amd64 line; UNIT_TEST_REPORT no longer calls the
   library-layer fetches "live CLI smoke checks".

## Unverified list (unchanged unless noted)
- johal.in 87% figure: method/frame/date undisclosed, UNVERIFIED,
  never a baseline.
- ecosyste.ms downloads vs Hub pull_count: median diff 0.24%,
  max 595.91%; frame is ecosyste.ms ranking.
- Arm64 tags beyond the pagination cap or without an arm64/aarch64
  name token: bounded by sensitivity/audit, not eliminated.
- no_latest_tag repositories' version-tag arm64 status: not measured.
- Empty-metadata subgroup: whether those images actually contain
  arm64 variants behind blank Hub metadata is not measured (no
  registry-manifest follow-up); disclosed as metadata quality.
- Resin/arch-split artefact counts are name-pattern counts; not
  every resin/* case is proven an artefact, hence no subtraction.
- Single-annotator audit; private/other-registry builds and runtime
  emulation not measured.

## Verdict required
End your review with exactly one literal line, one of:
FINAL_VERDICT: PASS
FINAL_VERDICT: REVISE
FINAL_VERDICT: FAIL
REVISE/FAIL must list concrete, checkable defects (number, definition,
or claim, with the attachment and location). PASS means the headline,
definitions, dissolution, composition weighting, audit and novelty
position are all defensible as written.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
