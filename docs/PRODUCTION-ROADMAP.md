# Production Roadmap — Ethos Aegis

Production-ready = green CI you trust, reproducible releases, no surprise breakage.

## Phase 1 — Green CI
- [ ] CI gates on supported Python 3.12 (prepared: branch fix/ci-gates)
- [ ] Ruff/mypy blocking (remove `|| true`)
- [ ] Fix Pipeline Report failure (aggregator: fails because Python job fails and Sandbox is skipped; fix Python first — install succeeds on 3.15, full pytest fails in ~6s, so get the failing test name before assuming the 3.12 downgrade fixes it)
- [ ] Branch protection: required green checks, no bypass

## Phase 2 — Test integrity
- [ ] Coverage floor ratchet (today: fail_under = 0 in python/pyproject.toml)
- [ ] One test tree (today: test/, tests/, python/tests/)
- [ ] Matrix across claimed Python versions 3.10-3.12

## Phase 3 — Supply chain
- [ ] HuludWatch as required CI check (agent-config attack surface)
- [ ] Actions pinned to commit SHAs; least-privilege GITHUB_TOKEN
- [ ] Secret scanning + push protection; private vulnerability reporting
- [ ] Confirm SECURITY.md contact inbox is monitored

## Phase 4 — Release discipline
- [ ] One versioning story (immune 1.0.0, SDK 1.0.0, governance 0.1.0)
- [ ] Tagged releases + CHANGELOG per release
- [ ] License map settled (root CC0, python/ MIT, sdk/ MIT)

## Phase 5 — Hygiene
- [ ] Consolidate 19 workflows without dropping gates
- [ ] Large media to Git LFS / release assets; dedupe cells-navigation
- [ ] Complete docs/visuals/ (14 renders + poster in-repo)
