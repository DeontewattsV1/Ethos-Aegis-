# Security assurance case — Ethos Aegis

> Status: staged draft for owner review. This document argues why the
> security requirements below are met; it does not claim certification,
> an ATO, or a measured detection rate. Ethos Aegis is a research-grade
> defensive system. A verdict is evidence and recommendation — the
> integrating application's own authorization checks remain the
> enforcement boundary. A cleared result grants no permission to call
> a tool.

## Security requirements (what users can and cannot expect)

Users **can** expect the `python/` core to:

1. Inspect untrusted text input and return a structured verdict
   (severity, clearance, findings, purified payload or `None`) without
   executing the input, calling tools, or granting any capability.
2. Run with zero mandatory runtime dependencies (Python standard
   library only), so its supply chain is the interpreter itself.
3. Remember confirmed findings within the instance (MnemosyneCache)
   and flag exact/near repeats; memory is local to the instance
   unless the operator persists it.
4. Sign verdicts and chain audit entries with HMAC-SHA256 / SHA-256
   (`ethos_aegis.security.vault.SessionSeal`, `AuditLedger`) so
   tampering with stored records is detectable.
5. Fail closed on clearance: `CAUTION`, `GRAVE`, and `CONDEMNED`
   withhold clearance; only `VOID` and `TRACE` clear.

Users **cannot** expect:

- A guarantee that any given attack will be detected, or a published
  detection / false-positive rate, until benchmark results with their
  corpus caveats are published. Pattern and heuristic detection can
  be evaded by sufficiently novel phrasing.
- Confidentiality protection from `SecureVault` against an attacker
  who can read live process memory or the vault passphrase. With the
  `crypto` extra installed, stored records are AES-256-GCM encrypted
  (vetted `cryptography` library; per-entry PBKDF2-HMAC-SHA256 keys
  at 600,000 iterations, unique salt and nonce per entry, entry name
  bound as associated data, HMAC-SHA256 record tag verified in
  constant time). Without the extra the vault fails closed unless
  the operator explicitly opts into `allow_obfuscation=True`, which
  is XOR obfuscation — not encryption — and carries no
  confidentiality claim. The vault is an in-memory store, not
  encryption at rest across restarts; use an OS keyring or secret
  manager for that.
- Protection of systems the operator does not own, or authorization
  decisions. Detection never grants authority; CytokineCommand can
  only withhold an agent, never grant capability.

## Threat model

Assets: the integrity of the verdict, the availability of the
adjudication path, stored findings/audit records, operator secrets
supplied to optional adapters, and the integrity of the repository
and its CI.

Adversaries and threats considered:

- **Prompt-injection author** crafting input to evade detection
  (paraphrase, zero-width/bidi/homoglyph disguise, encoding,
  story-smuggling) or to exhaust resources (token flooding,
  repetition).
- **Memory poisoner** trying to get benign text inscribed as an
  antibody (false-positive lock-in) or duplicate findings counted as
  independent evidence. Mitigated by distinct-evidence aggregation:
  severity reflects distinct findings, never duplicate copies.
- **Supply-chain attacker** planting agent-config hooks or loader
  code in the repository (AI-Hulud class), compromising a GitHub
  Action, or publishing a malicious dependency update.
- **Tamperer** modifying stored verdicts, audit entries, or
  configuration after the fact.
- **Secret thief** reading committed code, CI logs, or process
  memory for API keys.

Out of scope: compromise of the host OS/interpreter, social
engineering of maintainers, physical attacks, and vulnerabilities in
a downstream model or application that ignores the verdict.

## Trust boundaries

1. **Untrusted input → adjudication pipeline.** All payload text is
   untrusted. It is normalized/purified (SanitasSwarm strips
   zero-width, bidi, and format controls; homoglyphs are mapped)
   before semantic scoring, and is never executed or interpolated
   into a shell, query, or tool call by the core.
2. **Core → integrating application.** The core returns data only.
   Authorization, tool dispatch, and destination checks live outside
   the boundary, in the application.
3. **Core → optional adapters / network.** Network access and
   external-tool execution (security-toolkit wrappers) are explicit
   opt-ins, separately granted; the core adjudication path makes no
   network calls and needs no API key.
4. **Repository → CI → release.** `main` is protected (PR required,
   required checks, no force-push/delete); Actions are pinned by
   commit SHA; HuludWatch gates agent-config attack surface; CodeQL,
   ruff (including bandit-style `S` rules), and mypy run as blocking
   checks; Dependabot monitors npm/pip/Actions/Docker; secret
   scanning with push protection and private vulnerability reporting
   are enabled. *(Owner: re-verify these settings at submission.)*
5. **Operator secrets → process.** Secrets come from the environment
   or operator configuration, never from committed code. See the
   `SecureVault` limitation above.

## Secure design principles applied

- **Least privilege / fail closed:** clearance is withheld at
  `CAUTION` and above; the control plane can only withhold, never
  grant; Docker runtime is non-root (uid 1001); CI token permissions
  are least-privilege.
- **Defense in depth:** independent layers (signature sweep,
  purification, semantic scoring, memory match, resource monitoring,
  final verdict) must all be bypassed at once; no single blocklist
  is the boundary.
- **Complete mediation of input:** every payload runs the full
  pipeline; disguises are normalized before scoring rather than
  matched raw.
- **Economy of mechanism:** zero-dependency stdlib core; small,
  auditable crypto surface (HMAC-SHA256, SHA-256, PBKDF2-HMAC-SHA256
  at 600,000 iterations, AES-256-GCM via the optional vetted
  `cryptography` extra, `secrets` CSPRNG, constant-time comparison).
- **Open design:** all detection logic, tests, and this assurance
  case are public; security does not depend on secrecy of patterns.
- **Honest measurement:** claims are labeled synthetic simulation /
  anatomical metaphor where applicable; conditional numbers are
  never quoted without their conditions.

## Common implementation weaknesses countered

- Injection (prompt, shell, SQL): input is data, never executed;
  subprocess use is confined to opt-in toolkit wrappers with scoped,
  provenance-recorded execution; no string-built queries in the core.
- Broken cryptography: no MD5/SHA-1/DES/RC4 in the codebase
  (searched 2026-12-20); keys/nonces from `secrets`; HMAC verified
  with `hmac.compare_digest`. The vault's former XOR obfuscation and
  100k-iteration PBKDF2 were replaced with AES-256-GCM and
  PBKDF2-HMAC-SHA256 at 600,000 iterations (OWASP minimum); legacy
  XOR records are re-encrypted on read and the vault fails closed
  without the `crypto` extra.
- Credential leakage: no secrets in code/fixtures (CONTRIBUTING rule,
  secret scanning + push protection, HuludWatch/TruffleHog
  provenance-safe observations); reports can contain input fragments,
  so only synthetic data should be shared.
- Resource exhaustion: EntropicWatch monitors payload length,
  repetition, and related signals; agent recursion is bounded by
  depth, child, and global step budgets.
- Tampering: hash-chained audit ledger and HMAC-signed verdicts;
  integrity fingerprints for source modules.
- Vulnerable dependencies: core has none; Dependabot + pip-audit /
  npm audit monitor the rest; dev-only alerts are assessed and
  recorded rather than silently ignored.

## Evidence pointers

- `SECURITY.md` (reporting, SLAs, scope), `docs/compliance/`
  (SSDF 800-218 mapping, POA&M, cATO evidence — self-assessment, no
  authorization claimed), `.github/workflows/ci.yml` and
  `codeql.yml`, `python/pyproject.toml` (ruff/mypy/coverage floor),
  `docs/RELEASING.md`, `docs/LICENSING.md`, `CHANGELOG.md`.
