# P076 ArmGap — Results summary (single source: results/summary.json)
Fetched 2026-12-24. Frame: ecosyste.ms hub.docker.com top 15,000 by total
downloads (rank 1 stakater/reloader 24,217,847,641; rank 15,000
amd64/swipl 59,340; 177 library/*). Sample n=550 (census 1-100; 150 each
101-1000/1001-5000/5001-15000, seed 20261224). Fetch errors 0/550; no 429.
Counts: has_arm64_latest 242, separate_tag_resolved 2,
truly_unresolved 145, no_latest_tag 130, no_linux_amd64 31.
HEADLINE truly-unresolved frame-weighted 36.7% (36.67%, FPC 95% CI
31.09-42.25%); unweighted 145/550 = 26.36% (secondary).
Contrasts weighted: raw amd64-only 36.89% (31.30-42.47%),
has_arm64_latest 30.23% (25.16-35.29%), no_latest_tag 25.04%
(20.09-30.00%), no_linux_amd64 7.84% (4.67-11.01%),
separate_tag_resolved 0.22% (0.00-0.57%).
Per stratum truly-unresolved: 8/100 (8.0%, census, no CI), 31/150
(20.67%), 44/150 (29.33%), 62/150 (41.33%). has_arm64_latest per
stratum: 72/100, 77/150, 55/150, 38/150 — the gradient is behavioural
(head repositories are far more often multi-arch), not mechanical,
except the official-image composition below.
Separate-tag dissolution is near-empty: only 2/550 resolve
(datasense/redis via 6.2.4-arm64; adoptopenjdk/openjdk15-openj9 via
aarch64-* tags), so raw 36.89% vs truly 36.67% barely differ. Negative
result: maintaining a separate arm64 tag is rare among head images;
arm64 support, when present, is almost always in `latest`.
no_latest_tag is large (130/550 sample, 25.04% weighted) and is NOT in
the headline: a quarter of the frame publishes no `latest` at all, so
"latest-tag arm64 share" statistics silently drop them. 20 of the 130
also 404 on repository metadata (23/550 repo-404 overall; 2
truly-unresolved and 1 no_linux_amd64 still answer on tags) — frame
staleness, disclosed, categories kept by tag evidence.
Official/community (sample): official n=41 — 35 has_arm64_latest,
5 no_latest_tag, 1 truly-unresolved (library/percona); community n=509,
truly-unresolved 144/509 = 28.29% sample. Official images being mostly
multi-arch is a constructive gradient; the headline is overwhelmingly a
community-image phenomenon (weighted composition 99.89% community,
sample n=144; official 0.11%, n=1).
Composition of truly-unresolved, frame-weighted (estimated frame total
5,500.7; sample n in brackets): pull bands <=1M 75.63% (63), 1-10M
16.48% (34), 10-100M 6.44% (28), 100M-1B 1.11% (11), >1B 0.13% (7),
unknown 0.22% (2); repo last_updated 2026: 22.11% (31), 2016-2019
combined 40.18% (51); amd64 size 50-200MiB 34.33% (50), 200MiB-1GB
38.18% (52), <=10MiB 7.28% (15). Unweighted shares are design
artefacts, not frame composition.
Sensitivity: 5/145 truly-unresolved have linux/arm64 under non-token
tags (version tags multi-arch while latest is amd64-only, e.g.
amazon/aws-efs-csi-driver, redash/redash, cloudforet/console); counting
any-tag arm64 would give 35.56% (30.01-41.11%) instead of 36.67%.
no_linux_amd64 split (31/550, 7.84% weighted): explicit non-amd64
platforms 17/550 (5.55% weighted; linux/arm/v7 x7, linux/ppc64le x5,
linux/s390x x3, windows/amd64 x1, linux/386 x1) vs empty platform metadata
14/550 (45.2% of the category sample, 2.29% weighted, CI
0.65-3.93%; blank os/architecture, incl. census-tier
amazon/amazon-ecs-agent rank 76). Empty metadata is not evidence of
windows/arm-only support; both subgroups stay out of the headline.
Tag-search truncation: anonymous pagination caps at offset 1000;
28 truly-unresolved initially truncated, oldest-1000 supplement fully
covered 6 (all remained truly-unresolved, 0 reclassified, named in
summary.json), 22 remain middle-truncated (SPEC Appendix A).
Audit (honest label): original per-case reasons were programmatic
cached-payload rechecks; in R1 revision each random-40 case was read
individually and semantically classified (single annotator,
disclosed): 32 ordinary amd64-only, 2 arch-split sibling repos
(amd64/httpd, homeassistant/amd64-addon-duckdns), 4 historical Resin
device images (incl. resin/generic-aarch64-node), 1 any-tag
(cloudforet/console), 1 armhf-only (v2tec/watchtower). Field verdicts:
32 correct full-table, 7 correct within searched tags, 1
correct-per-spec flagged; separate-tag 2/2. 6/40 are organisation/
metadata artefacts, not maintainer omissions. Whole sample:
resin/* 16/145 truly-unresolved (17.21% of weighted TU set; 12/22
still-truncated), arch-split name pattern 4/145 (4.12% weighted);
disclosed, not subtracted from the headline.
Pilot (n=48, seed 20261225, pre-freeze): has_arm64_latest 23,
truly_unresolved 15, no_latest_tag 9, no_linux_amd64 1, separate 0.
Frame-vs-Hub downloads: median relative difference 0.24% (n=527),
max 595.91% (supabase/pg_prove, rank 11814, frame 104,664 vs Hub
pull_count 728,363) — ecosyste.ms ranking lags Hub counters for some
repositories; frame is ecosyste.ms's ranking, stated as such.
Baseline: raw amd64-only is the Hub tags API field identity check,
stated as such; no docker/buildx on this VM, no imagetools claim.
Interpretation limit: public variant gap only. We do not claim images
are unusable on arm64 (emulation/self-build/other registries possible),
nor that arm64 builds do not exist under other names.
