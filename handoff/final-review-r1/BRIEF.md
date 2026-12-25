# P076 ArmGap — Final review R1 brief

请独立思考，不要迎合作者：逐条核对附件中的数字与定义，发现问题请
直接指出，不要因为结论看起来合理就放行。

## Coverage statement
This package contains everything the headline depends on: paper.pdf /
paper.tex, RESULTS_SUMMARY.md, summary.json (single source of numbers),
SPEC_FREEZE.md (frozen after pilot, before main fetch; Appendix A
records the anonymous tag-pagination cap discovered afterwards),
NOVELTY_REVIEW.md, UNIT_TEST_REPORT.md, and src core.py / cli.py /
fetch.py. Raw cache payloads and the full snapshot are in the Drive
project folder / release zip, not attached here; summary.json carries
counts, weighted estimates, composition, audit cases with per-case
reasons, sensitivity and truncation lists sufficient to check every
number in the paper. If you cannot read an attachment, say so
explicitly instead of assuming its contents.

## Main result (including negative results)
Frame: ecosyste.ms hub.docker.com top 15,000 by downloads, fetched
2026-12-24. Preregistered stratified n=550 (census 1-100; 150 each
101-1000/1001-5000/5001-15000, seed 20261224), pilot n=48 disclosed in
SPEC_FREEZE. Truly-unresolved (latest has linux/amd64, no linux/arm64,
no separate arm64/aarch64 tag with a real linux/arm64 image):
36.7% frame-weighted (36.67%, FPC 95% CI 31.09-42.25%); counts
has_arm64_latest 242, truly_unresolved 145, no_latest_tag 130,
no_linux_amd64 31, separate_tag_resolved 2, fetch_error 0.
Negative results, not hidden: separate-tag dissolution is near-empty
(2/550, 0.22% weighted; raw amd64-only 36.89% vs headline 36.67%);
no_latest_tag is 25.04% weighted and unclassified for arm64 (kept out
of the headline both ways); 5/145 truly-unresolved have arm64 under
non-token version tags (any-tag sensitivity 35.56%); 22
truly-unresolved remain middle-truncated by the anonymous 1000-offset
tag-pagination cap after newest+oldest search; 23/550 repositories
404 on metadata (frame staleness). Audit: random 40 truly-unresolved
32 correct full-table / 7 correct within searched tags / 1
correct-per-spec flagged; separate-tag 2/2; single annotator.
Composition is frame-weighted only (summary.json): pull <=1M 75.63%
(sample n=63) of truly-unresolved; official 0.11% weighted (n=1,
library/percona) vs community 99.89% (n=144).
We do NOT claim images are unusable on arm64, that arm64 builds do not
exist elsewhere, or first-ever measurement. Baseline is the Hub tags
API field identity check; no docker/buildx on the VM, no imagetools
reproduction claimed.

## Prior art (live-checked 2026-12-24, detail in NOVELTY_REVIEW.md)
Gkikopoulos et al. 2021 (arXiv:2105.02606, ~11k images, hardware
features/architecture shares, unweighted, 2020-21); Turing Pi 2026-10
32 hand-picked images, 29/32 arm64, authors disclaim population
share; johal.in "87% of top-500 ship arm64" claim, method undisclosed;
Docker multi-platform / buildx imagetools official docs (mechanism,
not prevalence); Arm learning path single-image checks. Increment:
dated preregistered download-rank-frame estimate with dissolution
categories, weighted composition, audit, and a triage CLI.

## Unverified list
- johal.in 87% figure: method/frame/date undisclosed, UNVERIFIED,
  used only as a claim to test against, never as a baseline.
- ecosyste.ms downloads vs Hub pull_count: reconciled (median diff
  0.24%, max 595.91%), not assumed equal; frame is ecosyste.ms ranking.
- Arm64 tags beyond the pagination cap or without an arm64/aarch64
  name token: bounded by sensitivity/audit, not eliminated.
- no_latest_tag repositories' version-tag arm64 status: not measured.
- Anything about private/other-registry builds or runtime emulation.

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
