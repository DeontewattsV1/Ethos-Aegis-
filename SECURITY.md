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
