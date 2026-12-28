# NIST SP 800-218 (SSDF v1.1) Self-Attestation — Ethos Aegis

> **Self-attestation by the project owner. Not a certification.**
> This document is the owner's own statement of how Ethos Aegis is
> developed, mapped practice-by-practice to NIST SP 800-218 v1.1
> (Secure Software Development Framework). It is **not** an Authority
> to Operate (ATO), a Continuous ATO (cATO), a FedRAMP authorization,
> a DISA approval, or any government or third-party certification.
> Only a government Authorizing Official (AO), acting for a sponsoring
> organization, can grant an ATO/cATO; no sponsor, AO, ISSM, or ISSO
> exists for this project today, and none is claimed or implied here.
> No agency has reviewed, accepted, or endorsed this statement.
>
> Ethos Aegis is **research-grade software**. Its verdicts, scores, and
> cell states are evidence and recommendation only — never authorization
> for a tool call, a use of force, or a high-stakes decision (see
> [RED-LINES.md](compliance/RED-LINES.md)). Visualizations are synthetic
> simulations and anatomical metaphor, not live scans of a real system.
>
> Where a practice is only partly implemented, this statement says
> **Partial** or **Not met** and links the open item in the
> [POA&M](compliance/POAM.md). Nothing below should be read as
> "conformant with SSDF" as a whole: of the 19 practices, 2 are Met,
> 15 are Partial, and 2 are Not met as of the evidence commit below.

## Attestation metadata

| Field | Value |
|---|---|
| Product | Ethos Aegis — sovereign AI immune architecture (prompt-injection detection, purification, attack memory, verdict before a model sees the payload) |
| Repository | `DeontewattsV1/Ethos-Aegis-` (public) |
| Framework | NIST SP 800-218 v1.1, practice level (PO, PS, PW, RV; there is no PW.3 in v1.1) |
| Evidence commit | `433a563bece9b1cf05df1804c311128d26e606c3` on `main`, read 2026-12-20. **Owner: update this SHA at signing if `main` has moved, and re-check any row whose evidence changed.** |
| Supersedes | The skeleton self-assessment in [SSDF-800-218.md](compliance/SSDF-800-218.md), which predates the coverage floor, DevSecOps gates, and SBOM workflow and is stale in those rows |
| Companion documents | [DOD-READINESS.md](compliance/DOD-READINESS.md) (gap matrix), [CATO-EVIDENCE.md](compliance/CATO-EVIDENCE.md) (evidence inventory; no cATO exists), [RED-LINES.md](compliance/RED-LINES.md), [POAM.md](compliance/POAM.md) |
| Attesting party | Deonté O'dell Watts / GoodShyt Group Inc. (author and affiliation as recorded in `CITATION.cff`) |
| Signature | _[Owner signature placeholder — sign here]_ |
| Date signed | _[YYYY-MM-DD placeholder]_ |

## Scope

This statement covers the development practices of the whole repository,
but the evidence is strongest for the primary distribution. The repo
ships several distributions (see [LICENSING.md](LICENSING.md) and
[RELEASING.md](RELEASING.md)):

| Component | Path | Version | In scope how |
|---|---|---|---|
| `ethos-aegis` Python immune core | `python/` | 1.0.0 | **Primary subject.** Zero mandatory runtime dependencies — pure Python standard library (`dependencies = []` in `python/pyproject.toml`); optional LLM/server extras are opt-in. MIT. |
| `ethos-aegis-governance` engine | repo root (`ethos_core/`, `agents/`, `graph/`, `simulation/`) | 0.1.0 | In scope; carries third-party runtime dependencies (pydantic, neo4j, networkx, etc. in root `pyproject.toml`), so supply-chain rows are weaker here than for the core. CC0-1.0. |
| SDKs (Node, Python, Go, Rust) | `sdk/` | 1.0.0 each (Go tag-versioned) | In scope. MIT each. |
| Docker image `ghcr.io/deontewattsv1/ethos-aegis` | root `Dockerfile` | per release | In scope. Packages the Node SDK as a library image; it is not a server. |
| Docs / living-docs scaffold `ethos-aegis-docs` | repo root `package.json`, `src/`, `scripts/` | 0.1.1, `private: true` | **Not shipped.** Dev-only tooling (vite/vitest/typedoc/typescript). Known open advisories against it are dev-only and are named under PW.4/RV.2 rather than hidden. |

Out of scope: any hosted deployment, customer environment, or model
provider. There is no production service operated by the project for
third parties, no FIPS 140-3 validated cryptographic module is claimed,
and no impact-level (IL) or CUI determination has been made.

## Status key

- **Met** — the practice is substantially implemented for the scope
  above, with evidence a reader can check in the repo.
- **Partial** — implemented in part, optional, report-only, dependent on
  GitHub settings that cannot be verified from code, or missing records.
- **Not met** — no working implementation today; the gap is stated
  plainly and tracked in the POA&M.

A note on GitHub settings: branch protection, secret scanning, push
protection, Dependabot alerts, and private vulnerability reporting are
repository *settings*, not code. The owner configured them on
2026-12-19 (protected `main` ruleset requiring a PR, conversation
resolution, up-to-date branches, and named status checks, with no
force-push/delete; secret scanning + push protection; Dependabot alerts
and updates; private vulnerability reporting). Those settings **cannot
be verified through the read access used to prepare this statement** —
[docs/PRODUCTION.md](PRODUCTION.md) records the same limitation — so
every row that depends on them is capped at Partial, and §"How to
verify" says what the owner should attach as evidence.

## PO — Prepare the Organization

| Practice | Status | Evidence in repo | Gap / POA&M |
|---|---|---|---|
| **PO.1** Define Security Requirements for Software Development | **Partial** | Security design principles in [SECURITY.md](../SECURITY.md) (stdlib-only core, HMAC-signed verdicts, hash-chained audit ledger, non-root Docker, no secrets in code); human-oversight constraints in [RED-LINES.md](compliance/RED-LINES.md); threat classes in [threat-taxonomy.md](threat-taxonomy.md); gap matrix in [DOD-READINESS.md](compliance/DOD-READINESS.md) | No system security plan (SSP), no consolidated security-requirements document, no IL/CUI determination. [POAM-08](compliance/POAM.md) |
| **PO.2** Implement Roles and Responsibilities | **Partial** | Single accountable owner: `.github/CODEOWNERS` (`* @DeontewattsV1`); contribution and review expectations in [CONTRIBUTING.md](../CONTRIBUTING.md); security contact and SLAs in [SECURITY.md](../SECURITY.md) | One maintainer = no separation of duties, no second reviewer, no documented security training, no succession/backup owner. The protected-`main` ruleset requires 0 approvals and retains admin bypass. [POAM-06](compliance/POAM.md) |
| **PO.3** Implement Supporting Toolchains | **Met** | CodeQL (actions, javascript-typescript, python) in `.github/workflows/codeql.yml`; Bandit + pip-audit in `.github/workflows/ci.yml` (`security` job); gitleaks secret scan, Trivy container scan, npm audit + govulncheck in `.github/workflows/devsecops-gates.yml`; HuludWatch agent-config gate in `ci.yml`; Dependabot in `.github/dependabot.yml`; ruff + mypy in `ci.yml` (`lint` job); CycloneDX SBOM generation in `.github/workflows/sbom-signing.yml` | Caveat, not hidden: the OWASP ZAP workflow (`.github/workflows/dast.yml`) targets an HTTP surface the library image does not expose, so DAST is not a working tool today (counted under PW.8). Toolchain outputs are workflow artifacts, not a retained evidence store (see PS.3). |
| **PO.4** Define and Use Criteria for Software Security Checks | **Partial** | Criteria are encoded as gates: Pipeline Report aggregator in `ci.yml` fails if any needed job fails; coverage floor `fail_under = 80` in `python/pyproject.toml`; Trivy gates on HIGH/CRITICAL fixable findings (`exit-code: '1'` step in `devsecops-gates.yml`); npm audit gates production deps at `--audit-level=high`; pre-tag checklist in [RELEASING.md](RELEASING.md); release checklist in [PRODUCTION.md](PRODUCTION.md) | No single criteria document; some checks are report-only by design (npm dev-dependency audit is `|| true`; the first Trivy step reports with `exit-code: '0'` before the gating step); Veracode workflow no-ops without secrets; exception/waiver process exists only as "pip-audit clean or exceptions documented with expiry" in PRODUCTION.md. |
| **PO.5** Implement and Maintain Secure Environments for Software Development | **Partial** | Actions pinned by full commit SHA with version comments across the workflows read for this statement (e.g. `actions/checkout@3d3c42e…`); least-privilege `permissions: contents: read` in `ci.yml`, `devsecops-gates.yml`, `codeql.yml` (write scopes declared per-job where needed, e.g. `sbom-signing.yml`, `release-packages.yml`); HuludWatch gate scans the agent-config/workflow surface; owner-configured protected `main`, secret scanning, and push protection (settings — see note above) | Settings unverified from code; single admin with bypass; CI installs some tools unpinned (see PW.6). [POAM-05](compliance/POAM.md), [POAM-06](compliance/POAM.md) |

## PS — Protect the Software

| Practice | Status | Evidence in repo | Gap / POA&M |
|---|---|---|---|
| **PS.1** Protect All Forms of Code from Unauthorized Access and Tampering | **Partial** | `.github/CODEOWNERS`; PR-only path to `main` per [CONTRIBUTING.md](../CONTRIBUTING.md) and owner-configured ruleset (no force-push/delete); gitleaks gate on PR/push/nightly; HuludWatch gate; SHA-pinned actions; digest-pinned Docker base image (`node:26-bookworm-slim@sha256:91800df0…` in `Dockerfile`) | Branch-protection and secret-scanning settings unverified from code; admin bypass retained; one CODEOWNER. [POAM-05](compliance/POAM.md), [POAM-06](compliance/POAM.md) |
| **PS.2** Provide a Mechanism for Verifying Software Release Integrity | **Not met** | Only guidance exists: [RELEASING.md](RELEASING.md) says record and roll back by image digest, and `sbom-signing.yml` grants the permissions signing would need | **No artifact signing, no checksums, no SLSA provenance are produced today** — the cosign / `attest-build-provenance` / attach-to-release steps in `sbom-signing.yml` are commented-out TODOs. A consumer cannot cryptographically verify a release. [POAM-02](compliance/POAM.md) |
| **PS.3** Archive and Protect Each Software Release | **Partial** | `sbom-signing.yml` generates CycloneDX SBOMs (Python environment + repo scan via anchore/sbom-action) on release publication and uploads them as a workflow artifact; [RELEASING.md](RELEASING.md) documents Syft SPDX generation and attaching SBOMs to the release; published tags/releases are treated as immutable (`v1.0.0` is never re-uploaded) | SBOMs are not attached to the GitHub release by the workflow, workflow artifacts expire, and no provenance record is archived with the release; no evidence was found that a published release actually carries an SBOM. [POAM-01](compliance/POAM.md), [POAM-02](compliance/POAM.md) |

## PW — Produce Well-Secured Software

| Practice | Status | Evidence in repo | Gap / POA&M |
|---|---|---|---|
| **PW.1** Design Software to Meet Security Requirements and Mitigate Security Risks | **Partial** | Secure-by-design constraints are architectural, not bolted on: CytokineCommand MDM can only *withhold* an agent, never grant capability or authorize a tool call; verdict ≠ authorization ([architecture.md](architecture.md), [RED-LINES.md](compliance/RED-LINES.md)); seven-class Maligna threat taxonomy ([threat-taxonomy.md](threat-taxonomy.md)); stdlib-only core removes runtime dependency risk; non-root container | No formal threat model (STRIDE/ATT&CK), no SSP, no data-flow/IL determination. The taxonomy classifies attacks on the product's subject matter; it is not a threat model of the software itself. [POAM-08](compliance/POAM.md) |
| **PW.2** Review the Software Design to Verify Compliance with Security Requirements and Risk Information | **Not met** | The PR template (`.github/PULL_REQUEST_TEMPLATE.md`) asks for security impact and rollback, which is code-change review | No design-review records, no threat-model review, no independent reviewer. [POAM-06](compliance/POAM.md), [POAM-08](compliance/POAM.md) |
| **PW.4** Reuse Existing Software and Check for Vulnerabilities in Reused Software | **Partial** | Primary core reuses almost nothing: `dependencies = []` in `python/pyproject.toml`. Dependabot weekly across npm, pip (root + `python/`), github-actions, and docker (`.github/dependabot.yml`, typescript capped <7 for typedoc peer range); pip-audit in CI; npm audit + govulncheck in `devsecops-gates.yml`; per-distribution license map in [LICENSING.md](LICENSING.md); [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) | Governance engine and optional extras use version *ranges*, not locked/hashed pins; no Python lockfile; no documented component-approval criteria; the private docs scaffold carries known open dev-only advisories (vite/vitest/typedoc family — see [PRODUCTION.md](PRODUCTION.md) dependency audit) that are reported, not gated. |
| **PW.5** Create Source Code by Adhering to Secure Coding Practices | **Partial** | Ruff with security (`S`) rules selected in `python/pyproject.toml`; blocking mypy in `ci.yml` lint job (with `pipefail`); Bandit in the CI security job; CONTRIBUTING rules (no secrets in code/fixtures/commits, never weaken tests or gates); PR template checklist | No written secure-coding standard; the CI ruff invocation selects a narrower rule set (`F811,W605,E711,E712`) than the project config; several `S` rules are ignored with stated reasons in `python/pyproject.toml`; mypy runs non-strict for the core. |
| **PW.6** Configure the Compilation, Interpreter, and Build Processes to Improve Executable Security | **Partial** | SHA-pinned actions; digest-pinned base image; least-privilege workflow tokens; Docker image strips bundled npm/corepack, runs as uid/gid 1001 with `nologin` shell, minimal `.dockerignore` context, `HEALTHCHECK` that loads the SDK; cyclonedx-bom pinned (`==9.0.2`) in `sbom-signing.yml` | CI tool installs are unpinned (`pip install ruff mypy`, `bandit pip-audit`, `govulncheck@latest`); no reproducible-build claim or verification; no compiler-hardening flags apply to the Python core, and none are claimed. |
| **PW.7** Review and/or Analyze Human-Readable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | **Partial** | CodeQL on PR/push/weekly for actions, JS/TS, and Python (`codeql.yml`); Bandit + ruff `S` rules; HuludWatch scan of agent-config surface; gitleaks; PR template security checklist; CODEOWNERS | Human review is a single owner with 0 required approvals — there is no independent review. CodeQL findings handling (triage SLA, dismissal policy) is not documented. [POAM-06](compliance/POAM.md) |
| **PW.8** Test Executable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | **Partial** | Test matrix Python 3.10–3.15 plus macOS/Windows Private Shield jobs, sandbox smoke, and HuludWatch unit tests in `ci.yml`; coverage floor `fail_under = 80` (`python/pyproject.toml`; 81.92% measured 2026-12-20 per [PRODUCTION.md](PRODUCTION.md)); coverage/JUnit artifacts per version; Trivy container gate | No fuzzing. DAST is **not functional**: `dast.yml` runs weekly against `http://127.0.0.1:8080/healthz`, but the image is a library with no HTTP server, so the job cannot pass as written — it is a placeholder, not evidence. Coverage floor applies to the Python core only. Detection/false-positive efficacy is not yet published as a benchmark, so no detection-rate claim is made here. |
| **PW.9** Configure Software to Have Secure Settings by Default | **Partial** | Container defaults: non-root user, no npm/corepack, production env, digest-pinned base; core defaults to zero dependencies and no network requirement; SECURITY.md principles (secrets via vault, never in code); demo authentication is simulated OAuth/passkey only — no password collection | No consolidated secure-configuration guide for deployers; default-settings review is not recorded per release; optional server/LLM extras widen the surface when enabled and their defaults are not separately attested here. |

## RV — Respond to Vulnerabilities

| Practice | Status | Evidence in repo | Gap / POA&M |
|---|---|---|---|
| **RV.1** Identify and Confirm Vulnerabilities on an Ongoing Basis | **Met** | Dependabot weekly (5 ecosystems) + owner-enabled Dependabot alerts; pip-audit and Bandit in CI with JSON artifacts; CodeQL weekly; gitleaks + Trivy + npm audit + govulncheck on PR, push to `main`, and nightly schedule (`devsecops-gates.yml`); private reporting channel in [SECURITY.md](../SECURITY.md) (GitHub Private Security Advisory preferred, email fallback) | Caveats: Dependabot alert *contents* could not be read with the access used here, and the SECURITY.md email inbox (`deonte@goodshyt.fun`) is unconfirmed as monitored and differs from the package author domain — the advisory channel does not depend on it. [POAM-09](compliance/POAM.md) |
| **RV.2** Assess, Prioritize, and Remediate Vulnerabilities | **Partial** | Published SLAs in [SECURITY.md](../SECURITY.md): 48h acknowledgement, 5-business-day assessment, 30-day patch (7 days critical), disclosure after patch; Dependabot PR flow with weekly cadence; [POAM.md](compliance/POAM.md) tracks weaknesses with severity and milestones; Trivy/npm gates block on fixable HIGH/CRITICAL in shipped surface | No remediation evidence log (no record of past vulns assessed/patched against the SLAs); POA&M dates are proposals, several items are stale (see currency note below); dev-only scaffold advisories remain open by decision, documented in PRODUCTION.md. [POAM-09](compliance/POAM.md) |
| **RV.3** Analyze Vulnerabilities to Identify Their Root Causes | **Partial** | HuludWatch immunization/memory and the MnemosyneCache antibody-memory design turn confirmed attack patterns into retained detection memory ([ai-hulud-defense.md](ai-hulud-defense.md)); CHANGELOG discipline in [RELEASING.md](RELEASING.md) | That memory is about attacks the product detects, not root-cause analysis of vulnerabilities *in* Ethos Aegis. No postmortem/RCA records for the project's own vulnerabilities exist. |

## Summary counts

| Group | Met | Partial | Not met |
|---|---|---|---|
| PO (5) | 1 | 4 | 0 |
| PS (3) | 0 | 2 | 1 |
| PW (8) | 0 | 7 | 1 |
| RV (3) | 1 | 2 | 0 |
| **Total (19)** | **2** | **15** | **2** |

Top gaps, in the order a reviewer should care about them:

1. **PS.2 Not met** — releases are unsigned and carry no provenance; a
   consumer cannot verify release integrity. ([POAM-02](compliance/POAM.md))
2. **PW.2 Not met / PO.1–PW.1 Partial** — no SSP, no formal threat
   model, no design-review records. ([POAM-08](compliance/POAM.md))
3. **PO.2 / PW.7 Partial** — single maintainer, 0 required approvals,
   admin bypass: no independent review or separation of duties.
   ([POAM-06](compliance/POAM.md))
4. **PS.3 Partial** — SBOMs are generated into expiring workflow
   artifacts, not archived with releases. ([POAM-01](compliance/POAM.md))
5. **PW.8 Partial** — DAST workflow cannot pass against a library
   image; no fuzzing; no published detection/false-positive benchmark.

## POA&M currency note

[POAM.md](compliance/POAM.md) is a starter template and is partly stale
against the evidence commit. The owner should refresh it when signing;
until then, read it with these corrections:

- **POAM-03** (container unhardened): largely done — base image is
  digest-pinned, `HEALTHCHECK` and `.dockerignore` exist, npm/corepack
  stripped. Compose-file status was not re-verified for this statement.
- **POAM-04** (no DAST/container/secret gate): container (Trivy) and
  secret (gitleaks) gates have landed in `devsecops-gates.yml`; DAST
  landed in form but is non-functional (see PW.8), so this item is
  only partly closed.
- **POAM-07** (coverage floor 0): done — `fail_under = 80`.
- **POAM-01 / POAM-02** (SBOM; signing/provenance): SBOM generation
  exists but is not archived with releases; signing/provenance remain
  TODO comments. Both stay open.
- **POAM-05, POAM-06, POAM-08, POAM-09, POAM-10**: still open as written
  (POAM-10 is narrowed by [RELEASING.md](RELEASING.md) and
  [LICENSING.md](LICENSING.md), which now document the version/license
  split; the `CITATION.cff` license-scope flag in LICENSING.md is
  resolved -- the citation file lists CC0-1.0 and MIT with their
  component scope).

One further correction for the owner: [RELEASING.md](RELEASING.md)
states that "CI already generates SBOM and provenance evidence." As of
the evidence commit CI generates SBOMs only; provenance is not
generated. That sentence should be fixed so the release docs do not
overstate PS.2/PS.3.

## How to verify these claims

Everything above is checkable from the public repo at the evidence
commit, except the GitHub-settings items flagged as owner-configured:

1. **Read the evidence files** linked in each row — workflows in
   `.github/workflows/` (`ci.yml`, `codeql.yml`, `devsecops-gates.yml`,
   `sbom-signing.yml`, `dast.yml`, `release-packages.yml`),
   `.github/dependabot.yml`, `.github/CODEOWNERS`, `Dockerfile`,
   `python/pyproject.toml`, `SECURITY.md`, `CONTRIBUTING.md`, and
   `docs/compliance/`.
2. **Check the gates actually run**: the Actions tab shows CI, CodeQL,
   and DevSecOps Gates runs per PR/push/night, including the Pipeline
   Report, HuludWatch, Trivy, and gitleaks jobs and their artifacts
   (coverage XML, Bandit/pip-audit JSON, Trivy SARIF, SBOM artifact on
   release runs). A green badge alone is not the claim — the named
   jobs are.
3. **Reproduce locally** (Python core): `cd python && pip install -e
   ".[dev,test]" && pytest tests/` and confirm the coverage floor in
   `python/pyproject.toml` (`fail_under = 80`) is enforced. Confirm
   `dependencies = []` for the stdlib-only claim.
4. **Confirm the negatives**: search the repo for `cosign` and
   `attest-build-provenance` — they appear only as TODO comments in
   `sbom-signing.yml` (PS.2 Not met). Read `dast.yml` against the
   `Dockerfile` — no server, no `/healthz` (PW.8).
5. **Settings evidence (owner to attach at signing)**: screenshots or a
   settings export showing the protected-`main` ruleset, secret
   scanning + push protection, Dependabot alerts, and private
   vulnerability reporting. Until attached, rows depending on settings
   stay Partial. ([POAM-05](compliance/POAM.md))
6. **Release evidence**: inspect the latest GitHub release for attached
   SBOM/signature/provenance assets. As of the evidence commit, expect
   none — that absence is the PS.2/PS.3 finding, stated rather than
   papered over.

## Review cadence

The owner should re-attest (new date, new evidence commit, updated
statuses) at each release, when a POA&M item closes, or at least
quarterly — whichever comes first. A stale attestation is worse than a
partial one: if the evidence commit no longer matches `main`, treat
this statement as historical.

---

**Attested by:** Deonté O'dell Watts / GoodShyt Group Inc.

Signature: _[placeholder]_ &nbsp;&nbsp; Date: _[YYYY-MM-DD placeholder]_

*This is a self-attestation of development practices against NIST
SP 800-218 v1.1. It is not an ATO, cATO, FedRAMP authorization, or any
certification, and it does not claim SSDF conformance as a whole.
Authorization decisions belong to a government Authorizing Official
for a sponsored system; no such sponsorship exists today.*
