# Roadmap — Ethos Aegis (next 12 months)

> Status: staged draft for owner review. Dates beyond the locked
> launch are intentions, not promises; update or delete stale items
> rather than letting them rot. Production-engineering phases live in
> `docs/PRODUCTION-ROADMAP.md`; this page is the product roadmap.

## Now — launch window (to 2027-01-12)

- Launch readiness: go/no-go 2027-01-11, launch 2027-01-12 08:00 PT.
- Publish measured benchmark results (detection rate, false-positive
  rate, memory re-match) with synthetic-corpus caveats, whatever the
  numbers are.
- Keep good-first issues seeded so new contributors have an on-ramp
  after launch.
- Confirm the `SECURITY.md` contact inbox is monitored before
  inviting vulnerability reports publicly.

## Next — hardening (Q1–Q2 2027) [owner: confirm]

- Replace `SecureVault` XOR obfuscation with a vetted AEAD (optional
  dependency) or relabel it obfuscation-only everywhere; raise
  PBKDF2 iterations to current OWASP guidance.
- OpenSSF Best Practices Badge: earn Passing, then work the Silver
  gaps (signed releases, governance continuity, assurance case).
- Signed releases with a documented verification path; SBOM per
  release.
- Dynamic analysis: add fuzzing/property-based tests for the
  purifier and adjudication entry points.
- Decide PyPI publication for `ethos-aegis` (source install only
  today, stated plainly in the README).

## Later — ecosystem (H2 2027) [owner: confirm]

- Recruit a second maintainer/reviewer (bus factor ≥ 2).
- SDK parity as the core contract evolves; breaking contract changes
  take major bumps per `docs/RELEASING.md`.
- Coverage ratchet above the current 80% floor as tests grow.

## Explicitly not doing

- No certification, ATO, or compliance claim the project has not
  earned; government authorization belongs to an Authorizing
  Official.
- No hosted service or paid tier that narrows the CC0/MIT grants
  already made; any future services are additive.
- No detection-rate marketing without published, reproducible
  measurement.
- The AEGIS-750 monitor evaluates AI systems, never human or animal
  patients.
