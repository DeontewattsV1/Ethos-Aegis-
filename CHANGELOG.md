# Changelog

All notable changes to this project are documented here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [docs/RELEASING.md](docs/RELEASING.md) — each
distribution (Python core, governance engine, SDKs, visuals) versions
independently, and the Unreleased section collects what has landed since
the last tag.

## Unreleased

### Fixed

- **AEGIS-750 monitor honesty fixes.** Quarantine/release and connect
  changes commit only after the live bus acknowledges (pending state
  until then, visible rollback on failure); JSON/trace exports carry
  the run's recorded provenance and never relabel simulation as live;
  GRAVE/NOTE/INDETERMINATE verdicts no longer settle with a SANCTIFIED
  clearance message; server-supplied verdicts are validated and escaped;
  overlapping live runs cannot replace newer results; resonance displays
  the actual score (0.87 is the fixed assigned score on exact engram
  match). Bus `alarm` requires a grave final verdict plus a grave
  TaintBeacon finding; `resonance_key` is present only on recall.
  Embedded base64 images were externalized to `docs/visuals/cells/`.

### Security

- **`SecureVault` now encrypts with AES-256-GCM.** Stored values use
  the vetted `cryptography` library (new optional `crypto` extra:
  `python -m pip install -e "./python[crypto]"`), per-entry keys derived with
  PBKDF2-HMAC-SHA256 at 600,000 iterations (OWASP minimum, up from
  100k/50k), unique salt and nonce per entry, entry name bound as
  AEAD associated data, and an HMAC-SHA256 record tag verified in
  constant time. Records are versioned (`"v": 2`). **Breaking:** the
  vault now fails closed with `VaultCryptoUnavailable` when the extra
  is missing instead of silently XOR-obfuscating; the old behaviour
  remains only behind the explicit `allow_obfuscation=True` opt-in
  and is documented as not encryption. Legacy XOR records are
  detected, verified, and re-encrypted to AES-256-GCM on read (or
  eagerly via `migrate_legacy()`); `export_state()` /
  `SecureVault.from_state()` persist and restore a vault across
  instances. The
  core pipeline remains stdlib-only with zero mandatory dependencies.

### Added

- **AEGIS-750 motion-agent monitor (`monitor.html`).** Fourteen cell
  modules on a monitor bus, scrubbable motion timeline, per-cell
  inspector and trace, GIF / PNG / JSON export. Runs as a labeled
  in-page simulation without servers; with `services.cells.run_all` it
  drives the real Python cells (verdict, coverage, quarantine, antibody
  memory). Solo visuals now load from `docs/visuals/cells/`.
- Monitor bus: `/evaluate` returns `alarm`, `resonance`,
  `resonance_key` and per-cell `action`; a cell's `/connect` uses its
  explicitly advertised URL and never guesses a canonical port.

- **Threat taxonomy.** `docs/threat-taxonomy.md` expands all seven
  `MalignaClass` values (including `NaturalMaligna`) with the biological
  parallel, the digital manifestation, an inert synthetic example, the cell
  that answers it, and the depths it can produce. It also documents that
  `MetaMaligna` and `NaturalMaligna` have no emitter today.
- **Resonance-key explainer.** `docs/mnemosyne-resonance-key.md` documents the
  64-bit SHA-256 key, the separate engram structure, the fixed 0.87 recall
  score and the `veracity >= acuity` gate, collision behaviour, and the
  in-memory lifetime.
- **Board deep-link checklist.** `docs/board-deeplink-smoke-checklist.md`
  records that `?threat=` changes only the label, colour, and title, and that
  `?scan=` / `?response=` are label text with no behaviour.
- **Atlas keyboard audit.** `docs/atlas-keyboard-audit.md` records the 14/14
  focusable roster, the arrow-key cycle, and the focus-sync fix.
- **Disguise and vitality regressions.** Parametrized tests for the 30/50/70/85
  vitality bands, uppercase Cyrillic and Greek confusables, and the strip vs
  preserve rules for zero-width, bidi, and format characters.
- **The 14 cells, photo-grade.** Every defense and immunization cell now
  has a photorealistic, microscopy-grade render — translucent living
  membranes, violet lobed nuclei, granules, Y-receptors, gold instrument
  rings — in the README gallery, with the full-resolution 3840×3840 PNGs
  published as the `cells-4k-v1` release. Synthetic simulation /
  anatomical metaphor, as always.
- **Canonical URLs.** README, citation, and package metadata now point at
  one canonical home for the project instead of a spread of stale links.
- **Release discipline docs.** `docs/RELEASING.md` (one versioning scheme,
  tag rules, pre-tag checklist, Docker/SBOM notes) and
  `docs/LICENSING.md` (license per distribution, in one table).

### Changed

- **Purifier covers more invisible characters.** `SanitasSwarm` now strips
  bidi embeddings/overrides/isolates, directional marks, invisible operators,
  and deprecated format controls, while preserving ZWJ inside emoji sequences
  and leaving emoji presentation selectors untouched.
- **Homoglyph map covers uppercase and Greek.** The recursive purifier now
  maps uppercase Cyrillic, lowercase Cyrillic (`в к м н т`), and Greek
  uppercase/lowercase confusables, so mixed-script injections normalize before
  the sigil sweep.
- **Windows CI runs the product.** The Windows job now runs
  `examples/quickstart.py` plus the vitality, homoglyph, and zero-width
  regression files, not only `tests/private_shield/`.
- **CI is a real gate now.** Python 3.10–3.15 test matrix, GitHub Actions
  pinned by commit SHA, a HuludWatch supply-chain gate, and ruff + mypy
  as blocking checks with the codebase clean under both.
- **Docker image hardened.** Base image pinned by digest, non-root user,
  a healthcheck that verifies the SDK loads. `docker-compose.yml` now
  matches the image that actually exists.

### Removed

- **release-please retired.** Its config and manifest are gone and this
  changelog is hand-maintained per `docs/RELEASING.md`; it only ever
  covered the root docs scaffold.

### Fixed

- **Atlas arrow keys keep focus in sync.** Cycling cells with `ArrowLeft` /
  `ArrowRight` now moves DOM focus to the selected roster button, so the focus
  ring and the inspector agree and `Enter` activates the visible selection.
- **Plasma Forge alt text.** The README gallery alt text now names the
  Y-shaped receptors, completing the visual contract on all 14 renders.
- **Quickstart tolerance bug.** The getting-started path no longer trips
  over its own tolerance check on a clean first run.

## [0.1.1](https://github.com/DeontewattsV1/Ethos-Aegis-/compare/v0.1.0...v0.1.1) (2026-05-22)


### Features

* add make upgrade + powerful interactive REPL modes ([29d9d07](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/29d9d078742d5a659f499dd01e6cf1bbd8d2f962))
* add release-please changelog automation + StackBlitz quick-start badge ([935a317](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/935a3173925904acdd93f0b443564196db1f753a))
* **brand:** integrate Ethos Aegis identity kit (9 SVG marks + styleguide) ([01a62fe](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/01a62feb0ea32cffc1b977802872b73838f081d1))
* **celestial:** add Celestial Language + Agent Spec Pack package ([7c0ec56](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/7c0ec56a4636da6a9da4bad21dd2036ff3ec8fa5))
* **python:** integrate Ethos-Aegis Python subtree under python/ ([00bb89a](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/00bb89afe730c6729b560f96e61f518a5e370f6e))
* scaffold living-docs-template (typed observable + region-marker docs) ([9cbc1e5](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/9cbc1e584aec912af6dab63824bd7049c7225f87))
* scaffold living-docs-template (typed observable + region-marker docs) ([dec3ba1](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/dec3ba1fd51234177b18d5db43f54ce98480b27a))


### Bug Fixes

* address Devin Review findings from PR [#1](https://github.com/DeontewattsV1/Ethos-Aegis-/issues/1) ([4f204e3](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/4f204e312ad0d1f6cb9ca45caddffd56cfadd68d))
* address Devin Review findings from PR [#1](https://github.com/DeontewattsV1/Ethos-Aegis-/issues/1) (npm run docs, off-after-once, workflow_dispatch, stderr ordering) ([2da1abc](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/2da1abced2d904af3d2d07d8d0ca7dc3ace48f4b))
* **brand:** include ethos-aegis-preview.png in manifest assets list ([c368186](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/c36818612d628bde6482a10d5c09827a22ac04a1))
* **docs.yml:** drop branches:main on push so feature-branch pushes trigger live-docs regeneration ([41ec021](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/41ec02176aef88dc87f2c0c8326052fe288acec7))
* **docs.yml:** only bump last-verified stamp on push to main, not on PR ([94e6aac](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/94e6aacd0bc85a2fc0a1eb064e04316362f85453))
* **docs.yml:** quote if: expression and remove colon from commit msg trigger to fix YAML parse ([502b28c](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/502b28c833a1e19729e6240e43b0f5b0a7288acc))
* **gemini:** de-duplicate system instructions; flush trailing system ([ee0124b](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/ee0124bd57870c412e635b3b03e0d7f1c3fd60ed))
* **gemini:** preserve real assistant content after prelude (PR [#33](https://github.com/DeontewattsV1/Ethos-Aegis-/issues/33) \xf0\x9f\x93\x9d follow-up) ([de0c601](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/de0c601b2af745cb79813d977fda93e083e56983))
* **gemini:** preserve user/model role alternation in _to_gemini_contents ([6a9aa15](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/6a9aa155df00f229c5978a4999c07ed3612d54a2))
* **gemini:** synthesize user prelude for leading-assistant input (PR [#33](https://github.com/DeontewattsV1/Ethos-Aegis-/issues/33) \xf0\x9f\x9a\xa9 follow-up) ([79683da](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/79683dabddcc9b4b9e6950cbc6e60271dd878d85))
* **python:** align adapter signatures with BaseAdapter + fix stress-buffer invariant ([20a2849](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/20a2849b772e6481a8668805c75d57ee5bc2daae))
* **python:** NutrientPlex idempotency + CI cache key + dead code cleanup ([b73e05b](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/b73e05bf8e017851224a425ca268fc7f9a99dfdd))
* **repl:** defensive scenario error handling + cleaner upgrade:dry script ([1882a42](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/1882a42ae0184f93f94df99a21e95ec373c9ee99))
* **repl:** resolve SonarCloud findings + correct error scenario API usage ([35d36ba](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/35d36ba1b837c2d67cc229d8af8632dfcac0e8ce))


### Documentation

* **brand:** rename palette token 'Smoke Gray' to 'Smoke' for consistency ([7c32d00](https://github.com/DeontewattsV1/Ethos-Aegis-/commit/7c32d007226a11370808ab887ce772e715156d94))

