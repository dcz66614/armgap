# P076 ArmGap — Docker Hub linux/arm64 variant gap + arm-gap CLI

Headline (2026-12-24, top-15,000 Hub frame by ecosyste.ms downloads,
preregistered stratified n=550): truly-unresolved — `latest` has
linux/amd64, no linux/arm64, and no separate arm64/aarch64 tag with a
real linux/arm64 image — is 36.7% frame-weighted (95% CI 31.09-42.25%).
has_arm64_latest 30.23%, no_latest_tag 25.04%, no_linux_amd64 7.84%,
separate_tag_resolved 0.22%. See RESULTS_SUMMARY.md and
results/summary.json (single source); definitions frozen in
SPEC_FREEZE.md (Appendix A: anonymous tag-pagination cap).

## CLI
    arm-gap nginx                 # exit 0, has_arm64_latest
    arm-gap nginx:1.25            # tag in the reference is honoured
    arm-gap grafana/grafana --json
Exit 1 iff truly-unresolved, 2 on fetch error/429, 0 otherwise.
--json reports tags_truncated / tags_error_status /
tags_pagination_capped; a failed tag search is exit 2, never a
silent truly-unresolved. Repository+tag both 404 is CLI fetch_error
(the frame measurement keeps that evidence as no_latest_tag; see
SPEC_FREEZE.md Appendix B).
Rate-limited to <=2 req/s against the Docker Hub API v2; a 429 stops.

## Reproduce offline
    python3 scripts/analyze.py        # snapshot.jsonl -> summary.json
    python3 scripts/build_figures.py
    python3 scripts/verify_all.py     # fail-closed numeric closure
    python3 -m pytest -q
Online refetch: scripts/fetch_frame.py, scripts/fetch_main.py
(<=2 req/s, 429 = stop). Raw payloads cached under data/cache/
(not in the release zip; snapshot rows carry cache sha256).

## Layout
src/arm_gap/{core,cli,fetch}.py, tests/, scripts/, data/, results/,
research/, paper/ (paper.tex + paper.pdf), release/.
MIT licence. This measures a public variant gap only; it does not claim
an image cannot run on arm64.
