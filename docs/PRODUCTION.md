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

## Verified on 2026-12-20
- Full Python suite green with coverage 81.92% (floor 80).
- `examples/quickstart.py` runs and asserts the memory-recall path.
- Board deep links: all six `?threat=` keys change the label, colour, and
  title only. See [board-deeplink-smoke-checklist.md](board-deeplink-smoke-checklist.md).
- Atlas keyboard audit: 14/14 roster buttons are focusable; Arrow keys cycle
  cells and move DOM focus to the selected roster button; Arrow keys inside
  the vitality slider and the prompt textarea are not hijacked.
- README gallery: 14/14 renders carry the full alt-text contract (membrane,
  violet nucleus, granules, receptors, gold instrument ring, synthetic
  simulation).
- Windows CI now runs the quickstart plus the vitality, homoglyph, and
  zero-width regression files, not only `tests/private_shield/`.

## Dependency audit (2026-12-20)
- **npm (docs scaffold, dev-only):** 7 advisories — 1 critical (`vite`
  8.0.0–8.1.6, reached through `vitest`), 2 high (`brace-expansion`,
  `minimatch` through `typedoc`), 1 moderate (`typedoc`), 3 low (`vitest`
  family). `npm audit fix` proposes semver-major downgrades (`typedoc`
  0.23.25, `@vitest/coverage-v8` 5.1.1), so it was not applied blindly.
- **pip (dev-only):** `pip-audit -r python/requirements.txt` reports 40
  advisories against `filelock` 3.32.7 (fixes through 4.3.0), pulled in by
  `safety`. The runtime core is stdlib-only, so none of this ships.
- **Go SDK:** `govulncheck` needs the Go toolchain, which is not installed in
  this environment.
- **GitHub Dependabot** reports 12 open alerts on the default branch. The
  alerts API returns `Resource not accessible by integration` with the current
  token, so the remaining manifests need an owner-side review.

## Known gaps / deliberate trade-offs
- Branch protection ("Protect main" ruleset: PR required, required checks
  Pipeline Report / Lint & Format Check / HuludWatch AI-Hulud Gate /
  Python 3.10-3.12, conversation resolution, up-to-date branches, no
  force-push or deletion), secret scanning, push protection, Dependabot
  alerts/updates, and private vulnerability reporting were enabled and
  verified in Settings on 2026-12-19.
- CI tests every Python classifier declared by `python/pyproject.toml`:
  3.10, 3.11, 3.12, 3.13, 3.14 and 3.15.
- Coverage `fail_under = 80` in `python/pyproject.toml` (measured 81.92%
  on 2026-12-20): raise gradually as coverage grows, never by deleting tests.
- `docs/aegis-brief/docutype.html` is a self-contained 11.8 MB page: fifteen
  WebP renders and the 3D library are inlined as base64. It works offline from
  a single file, which is why it is inlined, but it is slow on first load and
  exceeds GitHub's 10 MB web-preview limit. Extracting the images would cut
  most of the weight and must be verified over both `http://` and `file://`
  before landing.
- Large brand media (~20 MB, incl. a 7.3 MB GIF and duplicated
  cells-navigation MP4/JPG under `assets/brand/` and `docs/aegis-brief/`)
  is committed directly. Migrate to Git LFS or release assets before the
  next media batch; both copies are referenced, so neither is deleted here.
- 21 top-level workflows overlap in places (CI, celestial, docs, readme,
  static, SDK and DevSecOps checks); the inert nested files under
  `.github/workflows/` have been removed. Consolidate triggers
  gradually; do not disable a gate to make CI pass.
- Release process, versioning and licensing: see
  [RELEASING.md](RELEASING.md) and [LICENSING.md](LICENSING.md).
- SECURITY.md contact email domain differs from package author email;
  confirm the monitored inbox and align.
