# P076 ArmGap — Research review (self-review before final review)
Strengths: preregistered frame/sample after a disclosed pilot;
anti-inflation categories (no_latest_tag 25.04% weighted and
no_linux_amd64 kept out of the 36.67% headline); separate-tag
dissolution verified against real images, and found near-empty (2/550)
— reported as a negative result, not hidden; frame-weighted
composition only; any-tag sensitivity bound (35.56%); case audit (programmatic field recheck +
per-case semantic classification; 6/40 artefact-flagged); fail-closed verify.
Weaknesses / threats: (1) frame is ecosyste.ms's download ranking,
which lags Hub pull_count for some repositories (median diff 0.24%,
max 595.91%) and contains stale entries (23/550 repo-metadata 404);
(2) `latest`-centric definition — repositories whose real release tags
are multi-arch but whose latest is amd64-only count as
truly-unresolved (bounded: 5/145, sensitivity above), and no_latest_tag
repositories may be fully multi-arch under version tags (not measured;
25.04% of frame weight is therefore unclassified for arm64, not counted
either way); (3) anonymous tag pagination cap leaves 22
truly-unresolved middle-truncated (28 = 6 completed by oldest-1000,
0 reclassified, + 22); (4) single-annotator audit, field recheck
programmatic; (5) no_linux_amd64 is 45.2% empty platform metadata
(14/31) -- disclosed split, not explicit non-amd64 support;
(6) one-day snapshot (2026-12-24), no longitudinal claim; (7) official
:= library namespace. None of these is repaired by redefinition after
the freeze; they bound the claim to: among head Hub repositories that
publish a linux/amd64 `latest`, the public linux/arm64 variant is
absent — in latest and in arm-token tags — for an estimated 36.7% of
the top-15,000 frame.
