# Threat Model

Last reviewed: 2026-12-20. This document records the threat modeling
performed for Ethos Aegis, its attack surface, the critical paths
through the software, and the mitigations in place. It is reviewed
whenever a release changes an interface, a trust boundary, or a
security control, and at least once per major version.

## System overview

Ethos Aegis is a library and service layer that inspects untrusted
input (prompts and tool payloads) before it reaches a model or tool,
and returns a verdict. Components include the Python package, the
TypeScript and Go components, the SecureVault storage code, the CI
and release pipelines, and the published release artifacts.

## Assets

- Integrity of the verdict: hostile input must not be passed as safe.
- Confidentiality of stored data protected by SecureVault AEAD.
- Integrity and authenticity of source, dependencies, and releases.
- Availability of the inspection path for legitimate input.
- Credentials and signing identities used by CI and releases.

## Attack surface

- Untrusted prompt and payload input to the inspection APIs and CLI.
- Files and configuration loaded at startup.
- Network listeners in service deployments.
- Dependencies from PyPI, npm, and Go modules.
- GitHub repository, pull requests, and GitHub Actions workflows,
  including workflow inputs supplied by trusted collaborators.
- Release artifacts, SBOMs, signatures, and attestations.

## Trust boundaries

1. Untrusted input crosses into the inspection pipeline; everything
   from callers is treated as hostile until a verdict is issued.
2. The inspection pipeline crosses to the model or tool only with a
   verdict and purified content.
3. Contributors cross into the repository only through pull requests
   gated by required status checks on the protected main branch.
4. CI crosses to release publishing only from a version tag, using
   short-lived OIDC identity and cosign keyless signing.

## Critical paths

- Input handling and verdict logic: injection, evasion, and
  parser-differential attacks are the primary concern.
- SecureVault AEAD encrypt and decrypt paths: nonce handling, key
  handling, and authentication-tag verification must fail closed.
- Dependency ingestion: a compromised or malicious dependency must
  be detected before merge or release.
- Release signing: artifacts must be bound to the tag, commit, and
  workflow identity that produced them.

## Threats and mitigations (STRIDE)

- Spoofing: maintainer accounts require MFA; release identity is the
  GitHub Actions OIDC identity recorded in Sigstore attestations.
- Tampering: protected main branch, required checks, DCO sign-off,
  signed release artifacts, SLSA provenance, and SHA-256 manifest.
- Repudiation: signed commits and attestations, audit logs, and
  published advisories record security-relevant actions.
- Information disclosure: secret scanning, gitleaks, push
  protection, least-privilege workflow permissions, and the secrets
  policy in SECURITY.md.
- Denial of service: input size limits, timeouts, and fail-closed
  verdicts; availability of a hosted deployment is the operator's
  responsibility.
- Elevation of privilege: escalated repository permissions are
  reviewed before granting (see GOVERNANCE.md); workflow inputs are
  passed through environment variables and validated, never
  interpolated into shell commands.

## Residual risks

- The project currently has a single maintainer, so non-author
  review approval cannot yet be enforced; required automated checks
  and the protected branch partially compensate.
- Detection is heuristic: novel prompt-injection techniques may
  evade inspection, so Ethos Aegis is one layer, not a guarantee.
- Hosted deployment hardening (network policy, rate limiting, key
  management for SecureVault) remains with the operator.
