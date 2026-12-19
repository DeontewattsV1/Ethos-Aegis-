# Ethos Aegis — DoD Government-Quality Deployment Readiness (Gap Matrix)

> **Status: PREPARED, NOT CERTIFIED.** This is a self-assessment gap matrix
> against public frameworks. It is **not** an Authority to Operate (ATO),
> Continuous ATO (cATO), FedRAMP authorization, DISA Provisional Authorization,
> Iron Bank approval, or any government certification. No authorizing official,
> ISSM/ISSO, or sponsoring DoD organization is identified in the repository.
> Audited: `main` @ `20c3d58fae940f9ae564b97c13bf2ddc9cb9f4f0` (2026-12-19),
> via GitHub connector reads. Synthetic simulation / anatomical metaphor
> labeling in the product is unchanged; a verdict never authorizes a tool call.

Legend: **Met** = evidence in repo today · **Partial** = exists but incomplete,
optional, or unverified in settings · **Missing** = no evidence found.
Owner: `Owner` = DeontewattsV1 (sole CODEOWNER, [.github/CODEOWNERS](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/CODEOWNERS));
`AO/ISSM` = government roles that do not exist yet and cannot be self-assigned.

## 1. DoD Enterprise DevSecOps 10 phases

| Phase | Status | Evidence | Gap / next action | Owner |
|---|---|---|---|---|
| Plan | Partial | [docs/PRODUCTION-ROADMAP.md](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/docs/PRODUCTION-ROADMAP.md), [docs/PRODUCTION-PHASE2-3.md](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/docs/PRODUCTION-PHASE2-3.md) (partly stale vs. current CI) | No system security plan (SSP), CONOPS, data-flow/classification (CUI/IL) determination, threat model (STRIDE/ATT&CK), or AI risk register. Write SSP + threat model before any sponsor discussion. | Owner, then AO/ISSM |
| Develop | Partial | [CONTRIBUTING.md](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/CONTRIBUTING.md), CODEOWNERS, PR templates/issues (per roadmap) | Single maintainer/CODEOWNER = no separation of duties, no required independent review evidence. Add second reviewer; enforce CODEOWNERS review in branch protection (settings, unverified). | Owner |
| Build | Partial | [ci.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/ci.yml): SHA-pinned actions, `permissions: contents: read`; [release-packages.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/release-packages.yml) builds GHCR image | CI `pip install ruff mypy bandit pip-audit` unpinned/unhashed; no reproducible-build claim; base image not digest-pinned. Pin tool versions+hashes; digest-pin base. | Owner (workflow) |
| Test | Partial | ci.yml matrix Python 3.10/3.11/3.12/3.15, blocking ruff+mypy, macOS/Windows Private Shield, sandbox smoke, HuludWatch gate; [security-toolkit.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/security-toolkit.yml), [sdk-go-security.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/sdk-go-security.yml) | Coverage `fail_under = 0` (docs/PRODUCTION.md); duplicate test trees; no DAST, fuzzing, or load test. Ratchet coverage from measured artifact; add DAST/fuzz (prepared workflow). | Owner |
| Release | Partial | release-packages.yml (GHCR + npm on release), [CHANGELOG.md](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/CHANGELOG.md), tags/releases exist | No SBOM, signing, provenance/SLSA, or release attestation attached to artifacts; version split python 1.0.0 / governance 0.1.0 / docs 0.1.1; license split CC0 root vs MIT python/sdk. Prepared sbom-signing workflow; settle version/license map. | Owner (workflow) |
| Deliver | Missing | GHCR publish only | No hardened/Iron Bank-style image, no artifact repository promotion gates, no offline/air-gap bundle. Harden image (deploy/), scan, sign, then promote by digest. | Owner |
| Deploy | Missing | [static.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/static.yml) GitHub Pages only; [docker-compose.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/docker-compose.yml) is stale/broken vs current [Dockerfile](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/Dockerfile) (targets `test-python` stage and Node 20/Go args the Dockerfile no longer has) | No IaC (Terraform/Helm/Kustomize search: 0), no DISA STIG'd platform, no IL2/4/5/6 environment. Staged k8s manifests are a starting point only, not a DISA-approved baseline. | Owner + platform AO |
| Operate | Missing | SECURITY.md response SLAs | No runbooks, IR plan, backup/restore, key management/FIPS-validated crypto, account management. Write ops/IR docs; do not claim FIPS. | Owner |
| Monitor | Partial | CodeQL weekly, Dependabot weekly, HuludWatch gate, hash-chained audit ledger claims in [SECURITY.md](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/SECURITY.md) | No ISCM plan, SIEM/log shipping, vuln-scan cadence evidence, POA&M. See CATO-EVIDENCE.md. | Owner, then ISSM |
| Feedback | Partial | Issues, Dependabot PR flow, morning briefing (outside repo) | No metrics/SLOs, incident postmortems, or user feedback loop in repo. | Owner |

## 2. Security gates (SAST / DAST / SCA / secrets / container)

| Gate | Status | Evidence | Next action |
|---|---|---|---|
| SAST | Partial | [codeql.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/codeql.yml) actions+JS/TS+Python, weekly+PR; Bandit + ruff `S` rules in ci.yml; [celestial-veracode.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/celestial-veracode.yml) **no-ops without secrets** and covers only celestial path | Make Veracode or equivalent mandatory or remove claim; add Semgrep/custom rules for agent-config surface. |
| DAST | Missing | No ZAP/Burp/Nuclei search hits | Prepared `dast.yml` against a locally-started demo endpoint; define target surface first (library vs HTTP service). |
| SCA / dependency | Partial | [.github/dependabot.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/dependabot.yml) npm/pip×2/actions/docker weekly, typescript <7 cap; pip-audit in ci.yml security job | pip-audit runs against CI environment, not a locked SBOM; no npm audit / govulncheck / cargo audit gate evidenced; no lockfile for Python. |
| Secret scanning | Partial | SECURITY.md private advisory link; HuludWatch agent-config gate; TruffleHog is a *toolkit integration*, not a CI gate on this repo | GitHub secret scanning + push protection are settings — **unverified** from code. Prepared gitleaks/TruffleHog CI job; owner verifies settings. |
| Container scan | Missing | No Trivy/Grype search hits; Dockerfile non-root uid 1001, nologin shell | Prepared container-scan job; fix compose; digest-pin base; add HEALTHCHECK (compose healthcheck is `node -e process.exit(0)` — always-true, not a health check). |
| IaC scan | Missing | No IaC to scan | Add IaC first, then Checkov/tfsec/kube-linter gate. |
| SBOM | Missing | Search `sbom/cyclonedx/spdx`: 0 hits | Prepared CycloneDX generation for Python+Node+image; attach to release. |
| Signing / provenance | Missing | Search `cosign/slsa`: 0; `provenance` hits are archive/demo provenance, not build provenance | Prepared cosign keyless + SLSA provenance via GitHub attestations; verify before deploy. |
| License compliance | Partial | CONTRIBUTING license map; THIRD_PARTY_NOTICES referenced by sdk/README | No automated license scan; CC0/MIT split must be explained to any government reviewer. |

## 3. NIST SP 800-53 (relevant subset — not a control baseline claim)

| Family | Status | Evidence / gap |
|---|---|---|
| AC Access Control | Partial | MDM withhold-only, quarantine; no IdP/RBAC/PIV-CAC, no least-privilege deployment identity evidenced |
| AU Audit | Partial | Hash-chained ledger + MDM audit log (in-code); no log retention, SIEM, AU-6 review process |
| CA Assessment/Authorization | Missing | No SSP, SAR, POA&M, AO — this package starts CA evidence only |
| CM Configuration Mgmt | Partial | SHA-pinned actions, Dependabot; 18 workflow files + 2 stray dirs under .github/workflows (incl. a directory literally named `cd Ethos-Aegis- python -m pip install -e .`) — hygiene gap; no CM baseline for deploy |
| CP Contingency | Missing | No backup/restore/DR evidence |
| IA Identification/Auth | Partial | Simulated OAuth/passkey in demo (not production auth); SECURITY.md inbox `deonte@goodshyt.fun` vs author `deonte@goodshyt.group` — monitored inbox unconfirmed |
| IR Incident Response | Partial | SECURITY.md SLAs; HuludWatch cleanup order in docs/ai-hulud-defense.md; no IR plan/tabletop |
| RA Risk Assessment | Missing | No threat model, vuln-scan POA&M, AI RMF profile |
| SA System/Services Acquisition | Partial | Dependabot, pinned actions; no SBOM/supplier attestation (SSDF self-attestation not done) |
| SC System/Comms Protection | Partial | Stdlib-only core, HMAC verdicts claimed; no FIPS 140-3 validated module, TLS config, boundary protection for a deployed service |
| SI System/Info Integrity | Partial | CodeQL/Bandit/pip-audit/HuludWatch; no DAST/container/secret CI gate, coverage floor 0 |
| SR Supply Chain Risk | Partial | HuludWatch + SHA pins strong; SBOM/signing/provenance missing (above) |

## 4. Human oversight & red lines (system constraints, to codify)

These are **constraints on Ethos Aegis itself**, stated for any government
evaluation. They are policy commitments, not certifications:

1. **No domestic surveillance** of U.S. persons, including via commercially
   acquired personal/identifiable information; no unconstrained monitoring of
   private information; intelligence use only under Fourth Amendment / FISA /
   EO 12333 authorities with a defined foreign-intelligence purpose.
2. **No directing autonomous weapons**; no use where law/regulation/policy
   (incl. DoD Directive 3000.09) requires human control over lethal force.
3. **No high-stakes automated decisions** without a human decisionmaker:
   Ethos Aegis verdicts are evidence/recommendation only — FinalityForge and
   CytokineCommand MDM can *withhold*, never grant capability or authorize a
   tool call. HITL step-up is required before consequential action.
4. **Human understanding**: every verdict must ship its findings, trace, and
   report-back so a human owner can explain and override it; measured vs
   simulated vs projected evidence stays labeled; synthetic data is never
   presented as a live scan of a real system.

Gap: these red lines are not yet a versioned policy file in the repo.
Next action: land `docs/compliance/RED-LINES.md` (staged) and reference it
from README/SECURITY.md.

## 5. Top gaps (ranked)

1. No sponsor/AO/ISSM, SSP, classification/IL determination — cannot enter ATO/cATO process.
2. No SBOM (SPDX/CycloneDX) for any artifact.
3. No artifact signing or SLSA provenance; releases promoted by tag, not verified digest.
4. Container not hardened to Iron Bank style: `node:26-bookworm-slim` unpinned, no digest, no HEALTHCHECK, shell present, no `.dockerignore`, compose file broken/stale.
5. No DAST, container scan, or secret-scan CI gate; GitHub security settings unverified.
6. No IaC / deployable hardened platform definition; Pages + GHCR only.
7. Single maintainer/CODEOWNER; branch protection required checks unverified in settings.
8. Coverage floor 0; unpinned CI tool installs; Veracode optional no-op.
9. No ISCM/POA&M/IR/runbook evidence for Operate-Monitor phases.
10. Version/license split and stale production docs (roadmap/phase2-3 predate current CI) confuse reviewers.
