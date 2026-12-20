# Releasing Ethos Aegis

One scheme for every distribution in this repository. Published versions are
never renumbered, retagged, or rewritten; this document governs what happens
next, not what already shipped.

## The distributions and their current versions

| Distribution | Path | Current version | Where the version lives |
|---|---|---|---|
| `ethos-aegis` (Python immune core) | `python/` | 1.0.0 | `python/pyproject.toml`, `python/ethos_aegis/__init__.py` (`__version__`), `python/ethos_4d/__init__.py` (`__version__`) |
| `ethos-aegis-governance` (root engine) | repo root | 0.1.0 | `pyproject.toml`, `ethos_core/__init__.py` (`__version__`) |
| Node SDK `@deontewattsv1/ethos-aegis-sdk` | `sdk/node/` | 1.0.0 | `sdk/node/package.json` |
| Python SDK `ethos-aegis-sdk` | `sdk/python/` | 1.0.0 | `sdk/python/pyproject.toml`, `sdk/python/ethos_aegis_sdk/__init__.py` (`__version__`) |
| Rust SDK `ethos-aegis-sdk` | `sdk/rust/` | 1.0.0 | `sdk/rust/Cargo.toml` |
| Go SDK | `sdk/go/` | (tag-versioned) | No version field in `go.mod`; Go modules take their version from the git tag (see tag rules below) |
| Docs scaffold `ethos-aegis-docs` (private, unpublished) | repo root | 0.1.1 | `package.json` |
| Brand assets | `assets/brand/` | 1.0.0 | `assets/brand/manifest.json` |

`CITATION.cff` deliberately carries no `version:` field today; add one only
when a citable release is cut, matching the tag being cited.

Note: `python/tests/test_distribution_metadata.py` asserts the `python/`
package version literally. Bumping that package means updating the test in
the same change — that is intentional, so a version bump is always a
reviewed, explicit act.

## The scheme

- **Semantic versioning per distribution.** Each row above versions
  independently. A change to the Node SDK bumps only the Node SDK; a change
  to the immune core bumps only `ethos-aegis`. Do not bump everything in
  lockstep to make numbers match — matching numbers that mean different
  things are worse than honest different numbers.
- **What bumps what:**
  - Patch (`1.0.0` → `1.0.1`): bug fixes, docs, CI, packaging fixes with no
    behavior change for callers.
  - Minor (`1.0.0` → `1.1.0`): new cells, new SDK surface, new optional
    capabilities — additive only.
  - Major (`1.0.0` → `2.0.0`): breaking API, verdict-schema, or wire-format
    changes. While a distribution is pre-1.0 (governance `0.1.0`, docs
    scaffold `0.1.1`), a minor bump may carry breaking changes, and the
    changelog must say so plainly.
- **SDKs track the core contract, not the core number.** When the core's
  adjudication contract changes incompatibly, every SDK that speaks it takes
  a major bump in the same release window, whatever its current number is.
- **Every version string for a distribution changes in one commit** — all
  locations in the table above, plus the metadata test where one exists.
  A half-bumped distribution does not get tagged.

## Tags

- **Code releases:** `v<major>.<minor>.<patch>` (e.g. `v1.0.0`, already
  published and immutable). The `v*` namespace belongs to the headline
  release of the project; when only one distribution ships, name that
  distribution in the release title and notes so nobody has to guess what
  the tag contains.
- **Go SDK:** Go tooling requires subdirectory module tags of the form
  `sdk/go/v<major>.<minor>.<patch>`. Use that form for Go SDK releases;
  do not expect a bare `v*` tag to version the Go module.
- **Visual / asset releases:** `<asset>-v<integer>` (e.g. `cells-4k-v1`,
  already published). Asset tags version the artwork set, not the code:
  a new render batch is `cells-4k-v2`, never a re-upload under `v1`.
- **Immutability:** a published release and its assets are never edited,
  replaced, or re-uploaded under the same tag. `v1.0.0` is immutable.
  If an asset is wrong, ship a new tag and say what changed; the old tag
  stays as the historical record people may already have pinned.

## Changelog discipline

- `CHANGELOG.md` keeps an **Unreleased** section at the top. Every merged
  change that a user could notice adds a human-readable line there in the
  same pull request — what changed for them, not a narration of the PR.
- When a release is tagged, Unreleased becomes that version's section with
  the date, and a fresh empty Unreleased section starts.
- Breaking changes get their own heading and a migration note, always.
- `release-please` was retired on 2026-12-19 (owner decision): its config
  and manifest were removed, and `CHANGELOG.md` is hand-maintained per
  this document. It only ever covered the root docs scaffold, never the
  Python package or the SDKs.

## Pre-tag checklist

- [ ] Full CI green on the exact commit being tagged (Python matrix,
      blocking ruff + mypy, HuludWatch gate, CodeQL, Pipeline Report).
      Classify any non-success check by name; a cancelled or optional
      check is named, never silently merged past.
- [ ] Version bumped in **every** location for the distribution (table
      above), metadata test updated where applicable.
- [ ] `CHANGELOG.md` Unreleased section reviewed, dated, and renamed to
      the release version; breaking changes called out.
- [ ] `CITATION.cff` version added/updated if this release is citable.
- [ ] Docker image builds from the tagged commit, runs as the non-root
      `aegis` user (uid 1001), and is referenced by digest in the notes.
- [ ] SBOM generated for the release (see below) and attached or linked.
- [ ] Release notes state what is *not* included (e.g. "Node SDK only;
      Python core unchanged at 1.0.0") when the tag is not a whole-project
      release.
- [ ] Rollback path identified: previous tag / previous image digest.

## Docker image and reproducibility

- The root `Dockerfile` packages the **Node SDK** as a library image
  (`ghcr.io/deontewattsv1/ethos-aegis`). It is not a server: the default
  command loads the SDK and prints its exports as a smoke check, then
  exits. Run your own entry point with
  `docker run --rm <image> node your-script.js` (mounting your script), or
  use the image as a base.
- The base image is pinned by digest
  (`node:26-bookworm-slim@sha256:91800df00693b328158b9ed5ed77eb28d63afdba500fed37789eed57dc17e214`,
  verified against Docker Hub on 2026-12-19). Updating the base means
  updating the digest in the same commit and noting it in the changelog;
  never float on a bare tag.
- The image runs as non-root `aegis` (uid/gid 1001) and carries a
  `HEALTHCHECK` that verifies the SDK module loads.
- A `.dockerignore` keeps the build context minimal (docs, assets, VCS
  metadata, and env files stay out); the image copies only `sdk/node/`.
- Reproducibility notes: the image copies only `sdk/node/package.json`,
  `src/`, `types/`, and `LICENSE` — no dependency installation step, so
  the layer contents are fully determined by the tagged commit plus the
  pinned base digest. Record the built image digest in the release notes;
  that digest, not a floating tag, is the rollback handle.

## SBOM

Generate a software bill of materials for each release with
[Syft](https://github.com/anchore/syft) (SPDX JSON):

```sh
# Source tree SBOM
syft dir:. -o spdx-json=sbom-source.spdx.json

# Built image SBOM
syft ghcr.io/deontewattsv1/ethos-aegis@sha256:<image-digest> \
  -o spdx-json=sbom-image.spdx.json
```

Attach both files to the GitHub release. CI already generates SBOM and
provenance evidence (DevSecOps gates, #583, plus the SBOM signing
workflow); use that output for the release when it covers the tagged
commit, and run the commands above by hand for anything it does not. The Python core (`python/`) is stdlib-only, so its
SBOM should be near-empty — if it is not, that is a finding, not noise.

## Licensing

Licensing is per distribution; see [LICENSING.md](LICENSING.md) for the
component-by-component table before redistributing any part of a release.
