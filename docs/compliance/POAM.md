# Plan of Action & Milestones (POA&M) — Starter

> Starter template populated from DOD-READINESS.md top gaps. No AO has
> accepted any risk below; dates are proposals for the owner to set.

| ID | Weakness | Severity | Milestone | Owner | Status |
|---|---|---|---|---|---|
| POAM-01 | No SBOM | High | CycloneDX in release workflow, attached to release | Owner | Open |
| POAM-02 | No signing/provenance | High | Cosign keyless + SLSA attestation, verify-by-digest doc | Owner | Open |
| POAM-03 | Container unhardened, compose broken | High | Digest-pinned minimal base, HEALTHCHECK, .dockerignore, compose fix or removal | Owner | Open |
| POAM-04 | No DAST/container/secret CI gate | High | Prepared workflows landed via owner session | Owner | Open |
| POAM-05 | Security settings unverified | Medium | Verify branch protection, secret scanning, push protection, private vuln reporting; record screenshots/settings export | Owner | Open |
| POAM-06 | Single CODEOWNER | Medium | Second reviewer + enforced CODEOWNERS review | Owner | Open |
| POAM-07 | Coverage floor 0 | Medium | Ratchet from measured CI coverage artifact | Owner | Open |
| POAM-08 | No SSP/threat model/IL determination | High | Draft SSP + STRIDE threat model | Owner | Open |
| POAM-09 | SECURITY inbox unconfirmed | Medium | Confirm monitored inbox, align domains | Owner | Open |
| POAM-10 | Version/license split, stale docs | Low | One versioning story; refresh PRODUCTION docs | Owner | Open |
