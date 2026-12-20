# Production Roadmap — Ethos Aegis

Production-ready = green CI you trust, reproducible releases, no surprise breakage.

## Phase 1 — Green CI
- [x] CI gates on supported Python (matrix 3.10, 3.11, 3.12, 3.15)
- [x] Ruff/mypy blocking (remove `|| true`)
- [x] Fix Pipeline Report failure (aggregator now fails closed on any non-success gate; CI green)
- [ ] Branch protection: required green checks, no bypass

## Phase 2 — Test integrity
- [x] Coverage floor ratchet (fail_under = 80; measured 81.68% on 2026-12-19)
- [ ] One test tree (today: test/, tests/, python/tests/)
- [x] Matrix across claimed Python versions 3.10-3.12 (plus 3.15)

## Phase 3 — Supply chain
- [x] HuludWatch as CI gate job in ci.yml (agent-config attack surface); branch-protection requirement still to confirm in Settings
- [x] Actions pinned to commit SHAs; least-privilege GITHUB_TOKEN (verify default token setting in Settings)
- [ ] Secret scanning + push protection; private vulnerability reporting
- [ ] Confirm SECURITY.md contact inbox is monitored

## Phase 4 — Release discipline
- [x] One versioning story (semver per distribution; see [RELEASING.md](RELEASING.md))
- [x] Tagged releases + CHANGELOG per release (immutable releases; see RELEASING.md)
- [x] License map settled (root CC0, python/ MIT, sdk/ MIT; see [LICENSING.md](LICENSING.md))

## Phase 5 — Hygiene
- [ ] Consolidate workflows without dropping gates (audit done 2026-12-19; now 21 top-level workflows, inert nested files removed; merges need owner call)
- [ ] Large media to Git LFS / release assets; dedupe cells-navigation
- [x] Complete docs/visuals/ (14 renders + poster in-repo)
