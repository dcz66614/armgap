# P076 ArmGap — Unit test report (2026-12-24)
`python3 -m pytest -q` => 22 passed (R1 revision + R2 close-out).
tests/test_core.py (12): arm64/v8 variant counts; unknown/unknown
attestation ignored; windows-only not headline; arm32-only and
amd64+arm/v7; no-latest-tag 404; fetch_error 500/None; separate-tag
resolution requires real linux/arm64 image (name-lying tags rejected);
token boundaries (warm64/arm64foo rejected, linux-arm64v8 accepted);
raw baseline identity; platform dedup/sort; queried-tag category names
+ exclusion (non-latest tags); empty platform metadata subgroup.
tests/test_fetch_cli.py (10): image splitting (library default,
docker.io prefix); exit codes 0/1/2 across has-arm64,
truly-unresolved, no-latest, windows-only, fetch-error, separate-tag;
429 => exit 2; repository-not-found => exit 2; --json output shape;
image:tag honoured not dropped (conflicting --tag / digest = exit 2);
non-latest category names via CLI; tag-search failure => exit 2 with
tags_truncated/tags_error_status in JSON (pagination cap alone =>
disclosed truncation, exit 1); repo-not-found JSON discloses the
measurement reading (no_latest_tag); pagination-capped flag set
when the default 10-page limit is exhausted with a next page
remaining (no page-11 request needed).
No network in tests (fetcher injected). The pilot/main fetches (598
repositories, 0 fetch errors, no 429) exercised the fetch/classify
library layer, not the arm-gap CLI entry point; no live CLI smoke
claim is made.
