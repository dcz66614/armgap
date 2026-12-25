# P076 ArmGap — Method note
Frame, sampling, definitions, rate limits and audit design are frozen in
SPEC_FREEZE.md (pilot disclosed there). This note records implementation
choices: Hub API v2 via requests (urllib chunked reads failed repeatedly
through this VM's egress proxy on 2026-12-24; requests/curl succeeded —
transport only, same endpoints); 0.55s request spacing (<=2 req/s); 429
is a hard stop; tag pages ordered last_updated desc, page_size=100, cap
50 pages, early stop on separate-tag resolution; official :=
namespace=="library" (no is_official field in the repo payload);
unknown/unknown attestation entries ignored; linux/arm64/v8 counts,
linux/arm/v7 does not; separate-tag resolution requires both an
arm64/aarch64/arm64v8 name token and a real linux/arm64 image in that
tag. Estimator: stratified frame-weighted proportion with FPC variance
(census stratum zero variance); composition via domain ratio estimator
with Taylor-linearised FPC variance. Snapshot rows carry cache sha256;
analyze.py is the only path from snapshot to summary.json.
