# P076 ArmGap — Novelty review (live-checked 2026-12-24)

All URLs below were read via web search on 2026-12-24. Items that could
not be verified are marked UNVERIFIED and are not relied on.

## Prior art
1. Gkikopoulos, Schiavoni & Spillner (2021), "Analysis and Improvement of
   Heterogeneous Hardware Support in Docker Images", arXiv:2105.02606 /
   DAIS 2021. One-year evolution analysis of ~11,000 Docker Hub images,
   focused on hardware-specific features (TEE/SGX, GPU), with architecture
   shares (x86-64 ~48% of images, s390x ~15%, arm64 fastest trending,
   +1.7%/month). Different estimand: share of images per architecture in
   an unweighted convenience sample in 2020-21, not a download-rank
   frame-weighted linux/arm64 gap among head repositories in 2026, and no
   separate-tag resolution or no-latest-tag category.
   https://arxiv.org/pdf/2105.02606 (read 2026-12-24)
2. Turing Pi (2026-10-27), "ARM64 Docker Compatibility: 32 Images
   Checked": 29/32 hand-picked references (19 official library) declared
   linux/arm64; authors state this does not describe the share of all
   Docker images. Small curated sample, no frame, no weighting.
   https://turingpi.com/arm64-docker-compatibility/ (read 2026-12-24)
3. johal.in claim "87% of top-500 images now ship arm64 variants"
   (Kubernetes-on-ARM64 post, "data pulled live", no method, frame, date
   or tag definition disclosed). UNVERIFIED as a measurement; treated
   only as an advocacy-style claim to test against, never as a baseline.
   https://johal.in/hot-take-you-run-kubernetes-134-arm64-graviton4
   (read 2026-12-24). The same site's 16-official-image size study
   (https://johal.in/docker-base-image-size-by-architecture, read
   2026-12-24) is a careful per-platform size measurement of images that
   all have arm64; it does not estimate a gap.
4. Docker official multi-platform documentation and
   `docker buildx imagetools inspect` (per-tag manifest-list inspection,
   unknown/unknown = attestation manifests):
   https://docs.docker.com/reference/cli/docker/buildx/imagetools/
   (read 2026-12-24). This is the mechanism/tooling, not a prevalence
   measurement. No docker/buildx exists on this VM, so we do not claim
   imagetools reproduction; our check is the Hub tags API field identity.
5. Arm Learning Path "Check container images for multi-architecture
   support" (manifest inspect / buildx / registry script for single
   images): https://learn.arm.com/learning-paths/cross-platform/docker/check-images/
   (read 2026-12-24). Single-image guidance, no population estimate.
6. Lin, Nadi & Khazaei (2020), "A Large-scale Data Set and an Empirical Study of Docker Images"
   (ICSME 2020): ~3.36M images; the 378,615 figure counts associated
   git repositories, not Docker Hub repositories, and its Fig. 6 does
   plot image architecture over time. It describes the 2020 Hub
   population/tagging, not a 2026 download-rank-frame arm64 gap with
   separate-tag dissolution.
   https://sarahnadi.org/assets/pdf/pubs/LinICSME20.pdf
   (canonical author PDF; corrected in R1 revision, read 2026-12-24)

## Increment (narrowed)
A dated (2026-12-24), preregistered, download-rank-stratified estimate of
the public linux/arm64 variant gap over the top-15,000 Hub frame
(ecosyste.ms ranking), with anti-inflation dissolution: separate
arm64/aarch64 tag resolution counted only when the tag really contains a
linux/arm64 image; no-latest-tag and no-linux-amd64 kept out of the
headline; raw amd64-only reported as the baseline contrast; frame-
weighted composition; case-level audit (programmatic field recheck +
per-case semantic classification, single annotator); plus a triage CLI
(arm-gap) implementing exactly the measured definitions. We do not claim
first-ever measurement of arm64 support, image unusability on arm64, or
anything about private/other-registry builds.

## Packaging self-check
Definitions in SPEC_FREEZE.md, src/arm_gap/core.py and the paper are the
same textually (category names identical); CLI exit codes tested;
headline recomputed from snapshot.jsonl by scripts/verify_all.py
(fail-closed). UNVERIFIED list: the johal.in 87% figure (method
undisclosed); ecosyste.ms download counts vs Hub pull_count (reconciled
in summary.json, not assumed equal); separate tags beyond the attained
2,000-tag search (newest 1,000 + oldest 1,000 under the anonymous
pagination offset cap; SPEC Appendix A) or without an arm64/aarch64
name token (bounded, disclosed, audited where sampled).
