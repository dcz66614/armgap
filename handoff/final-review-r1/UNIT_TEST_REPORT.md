# P076 ArmGap — Unit test report (2026-12-24)
`python3 -m pytest -q` => 15 passed.
tests/test_core.py (10): arm64/v8 variant counts; unknown/unknown
attestation ignored; windows-only not headline; arm32-only and
amd64+arm/v7; no-latest-tag 404; fetch_error 500/None; separate-tag
resolution requires real linux/arm64 image (name-lying tags rejected);
token boundaries (warm64/arm64foo rejected, linux-arm64v8 accepted);
raw baseline identity; platform dedup/sort.
tests/test_fetch_cli.py (5): image splitting (library default,
docker.io prefix, :tag); exit codes 0/1/2 across has-arm64,
truly-unresolved, no-latest, windows-only, fetch-error, separate-tag;
429 => exit 2; repository-not-found => exit 2; --json output shape.
No network in tests (fetcher injected). Live CLI smoke checks were the
pilot/main fetches themselves (598 repositories, 0 fetch errors, no 429).
