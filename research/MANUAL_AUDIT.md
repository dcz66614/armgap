# P076 ArmGap — Manual audit
Random 40 truly-unresolved (seed 7602) and both separate_tag_resolved
cases (2 <= 40, all audited), single annotator (construction agent),
disclosed. Each case was checked against the cached full/searched tag
table: latest platforms, any linux/arm64 image under any tag name,
arm64/aarch64-token tags, truncation status. Per-case independent
reasons are in results/summary.json (manual_audit) and
data/manual_audit.json.
Honest method label (R1 revision): the original per-case reasons were
programmatic cached-payload rechecks (template-generated), not manual
judgement. In revision, all 40 cases were read individually and given a
semantic_class + case-specific manual_note (summary.json): 32 ordinary
amd64-only, 2 arch-split sibling repositories (amd64/httpd,
homeassistant/amd64-addon-duckdns), 4 historical Resin device images
(resin/kitra520-golang, resin/artik5-alpine-buildpack-deps,
resin/generic-aarch64-node, resin/vab820-quad-node), 1 any-tag
(cloudforet/console), 1 armhf-only (v2tec/watchtower).
Field outcome unchanged: 32/40 correct on the full tag table, 7/40
correct within searched tags (newest+oldest 2000, middle truncated),
1/40 correct under the frozen token rule but flagged. No case was
misclassified under the frozen definitions, but 6/40 are organisation/
metadata artefacts, not maintainer omissions. separate_tag_resolved
2/2 correct. Whole-sample: 5/145 any-name arm64 tags (sensitivity);
resin/* 16/145 truly-unresolved (12/22 still-truncated), arch-split
name pattern 4/145 -- disclosed in summary.json, not subtracted.
