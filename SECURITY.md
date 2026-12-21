# Security Policy — Ethos Aegis

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.x     | ✅        |

## Reporting a Vulnerability

**Do NOT open a public GitHub issue for security vulnerabilities.**

Report privately via:
1. **GitHub Private Security Advisory** (preferred):  
   `https://github.com/DeontewattsV1/Ethos-Aegis-/security/advisories/new`
2. **Email**: deonte@goodshyt.fun

### What to include
- Affected module(s) and version
- Description of the vulnerability and its impact
- Reproduction steps or proof-of-concept
- Suggested fix (optional)

### Response timeline
| Stage | SLA |
|-------|-----|
| Acknowledgement | 48 hours |
| Initial assessment | 5 business days |
| Patch + CVE | 30 days (critical: 7 days) |
| Public disclosure | After patch release |

## Scope

In scope:
- Detection bypass (evading any SentinelCell without triggering CONDEMNED)
- Pattern injection into the GenesisEngine that produces false-negative patterns
- Cryptographic weaknesses in `ethos_aegis.security.vault`
- Dependency vulnerabilities with CVSS ≥ 7.0

Out of scope:
- Social engineering of maintainers
- Physical attacks
- Theoretical vulnerabilities without demonstrated impact

## Security Design Principles

1. **Zero mandatory runtime dependencies** — core pipeline runs on stdlib only; `SecureVault` encryption uses the optional `crypto` extra (below) and fails closed without it
2. **HMAC-signed verdicts** — `SessionSeal` signs every `AegisVerdict`
3. **Append-only audit ledger** — SHA-256 hash chain detects tampering
4. **Non-root Docker** — runtime image runs as uid 1001 (aegis)
5. **Secrets never in code** — use `SecureVault` for API keys, with the
   `crypto` extra installed (`python -m pip install -e "./python[crypto]"`): values
   are encrypted with AES-256-GCM from the vetted `cryptography` library,
   per-entry keys derived via PBKDF2-HMAC-SHA256 at 600,000 iterations
   with unique salt and nonce per entry. Without the extra the vault
   refuses to store secrets rather than downgrading; the explicit
   `allow_obfuscation=True` mode is XOR obfuscation, **not encryption**,
   and must not be relied on for confidentiality. Legacy XOR records
   from earlier releases are re-encrypted to AES-256-GCM on read.

## Published advisories and vulnerability data

Known vulnerabilities in released versions, and the current dated statement on them, are published in [docs/security/ADVISORIES.md](docs/security/ADVISORIES.md). As of 2026-12-20, there are no known published vulnerabilities in any released version of Ethos Aegis. When an advisory is needed, it will be published through [GitHub Security Advisories](https://github.com/DeontewattsV1/Ethos-Aegis-/security/advisories) with explicit affected-version ranges, and linked from that page and from the fixing release's notes.

## Support scope, duration, and end of life

The supported scope is the latest 1.x release line. Security fixes
are provided for the current minor release and the immediately
preceding minor release. A version line remains supported until an
end-of-life announcement is published in this file and in the
release notes at least 90 days before support ends. When a version
reaches end of life, security updates for it stop and users must
upgrade to a supported line; this will be stated explicitly in the
announcement. No version is currently at end of life.

## Managing secrets

- Secrets are stored only in GitHub Actions secrets or a password
  manager, never in code, issues, logs, or release artifacts.
- Access is least-privilege: only maintainers with a documented need
  can view or change a secret, and access is reviewed whenever
  roles change and at least quarterly.
- Short-lived OIDC credentials are preferred over long-lived tokens.
- Secrets are rotated at least annually, immediately on suspected
  exposure, and when a person with access leaves the project.
  Unused secrets are revoked.
- Secret scanning, push protection, and gitleaks run on the
  repository; a detected secret is treated as compromised.

## SCA and SAST thresholds

- SCA: a change is blocked when automated composition analysis
  (Trivy, HuludWatch, dependency review, Dependabot, npm audit,
  govulncheck, pip-audit) reports a known vulnerability of HIGH or
  CRITICAL severity, a malicious or compromised dependency, or a
  license outside the allowlist (MIT, Apache-2.0, BSD, ISC, and
  other permissive licenses reviewed by a maintainer). Copyleft
  licenses that would change the project's license obligations are
  not accepted without a documented maintainer decision.
- SAST: a change is blocked when static analysis (CodeQL and
  blocking lint) reports an error-level or HIGH/CRITICAL finding.
- Violations of these thresholds must be addressed before a
  release: by upgrading, removing, or replacing the component, or
  by fixing the finding. A release is not cut with an unaddressed
  threshold violation.
- Suppression is allowed only for a documented false positive or a
  vulnerability determined non-exploitable in this product, with
  the rationale recorded in the pull request and, for dependency
  vulnerabilities, in a VEX statement.

## VEX statements

When a known vulnerability in a component does not affect Ethos
Aegis, a VEX statement (OpenVEX or CycloneDX VEX) is published with
the affected release and linked from docs/security/ADVISORIES.md,
stating the product, component, vulnerability, status
(not_affected, affected, fixed, or under_investigation), and
justification. As of 2026-12-20 no known vulnerability requires a
VEX statement; the advisory index records that status.

## Threat model

See docs/security/THREAT_MODEL.md for the attack surface, critical
paths, and residual risks.
