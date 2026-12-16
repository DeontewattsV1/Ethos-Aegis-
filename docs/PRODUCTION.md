# Production readiness — Ethos Aegis

## What "production" means here
Ethos Aegis ships as several distributions (see CONTRIBUTING.md repo map).
The Python core (`python/`) is stdlib-only by design; verdicts, memory and
visualizations are evidence and recommendation, never authorization for a
tool call. Independent policy checks remain the enforcement boundary.

## Release checklist
- [ ] Version bumped in the distribution being released
      (`python/pyproject.toml`, root `pyproject.toml`, or SDK manifest)
- [ ] CHANGELOG.md updated
- [ ] Full CI green on the release commit (lint, Python, macOS/Windows
      Private Shield, security scan, sandbox smoke, CodeQL)
- [ ] `pip-audit` clean or exceptions documented with expiry
- [ ] Docker image builds, runs non-root (uid 1001), and is tagged by digest
- [ ] Release notes state breaking changes and migration steps
- [ ] Rollback path identified (previous tag / image digest)

## Repository settings to keep enabled (GitHub UI)
These cannot be set from code; verify in Settings:
- Branch protection on `main`: require PR, require status checks
  (CI report job + CodeQL), require conversation resolution,
  block force pushes and deletions.
- Secret scanning + push protection; Dependabot alerts and security updates.
- Private vulnerability reporting (SECURITY.md links to it).
- Actions: least-privilege default `GITHUB_TOKEN` permissions (read-only);
  workflows that write declare it explicitly.

## CI gates
Required before merge: CI report job, CodeQL, security scan, and the
placeholder-commit-message check. A red gate blocks merge; fix or rerun,
never bypass.

## Known gaps / deliberate trade-offs
- CI tests Python 3.15 only, while `python/` declares >= 3.10. Expand the
  matrix once 3.10-3.12 are verified green, or raise the floor.
- Coverage `fail_under = 0` in `python/pyproject.toml`: raise gradually as
  coverage is measured, never by deleting tests.
- Large brand media (~20 MB, incl. a 7.3 MB GIF and duplicated
  cells-navigation MP4/JPG under `assets/brand/` and `docs/aegis-brief/`)
  is committed directly. Migrate to Git LFS or release assets before the
  next media batch; both copies are referenced, so neither is deleted here.
- 19 workflows overlap (CI, celestial, docs, readme, static, SDK checks).
  Consolidate triggers gradually; do not disable a gate to make CI pass.
- SECURITY.md contact email domain differs from package author email;
  confirm the monitored inbox and align.
