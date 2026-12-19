# cATO / ISCM Evidence Skeleton — Ethos Aegis

> **No cATO exists.** Continuous ATO requires an accredited DevSecOps
> pipeline, an authorizing official, and Information Security Continuous
> Monitoring under a sponsoring organization. None is present. This file
> inventories what evidence the repo can already produce and what is missing,
> so a future sponsor/ISSM conversation starts from facts.

## Evidence the pipeline already produces (per run)
- CI gate results: lint (blocking ruff/mypy), Python matrix 3.10/3.11/3.12/3.15,
  macOS/Windows Private Shield, sandbox smoke, HuludWatch gate, Pipeline
  Report aggregator — [.github/workflows/ci.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/ci.yml)
- SAST: CodeQL (actions, javascript-typescript, python) on PR/push/weekly —
  [.github/workflows/codeql.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/codeql.yml)
- SCA: pip-audit JSON + Bandit JSON uploaded as `security-reports` artifact (ci.yml)
- Coverage + JUnit XML artifacts per Python version (ci.yml)
- Dependency updates: Dependabot weekly (npm, pip×2, github-actions, docker),
  typescript capped <7 for typedoc peer range — [.github/dependabot.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/dependabot.yml)
- Supply-chain agent-config defense: HuludWatch scan gate + unit tests (ci.yml job 7)
- Release artifacts: GHCR container + npm SDK on published release —
  [.github/workflows/release-packages.yml](https://github.com/DeontewattsV1/Ethos-Aegis-/blob/main/.github/workflows/release-packages.yml)

## Evidence missing for ISCM / cATO
- [ ] SBOM per release (CycloneDX/SPDX) retained with artifact
- [ ] Signed artifacts + SLSA provenance; admission verification by digest
- [ ] Container vulnerability scan reports + remediation SLA tracking
- [ ] DAST reports against deployed surface
- [ ] Secret-scanning / push-protection status (GitHub settings, unverified)
- [ ] Branch protection + required checks + CODEOWNERS enforcement (settings, unverified)
- [ ] POA&M with weakness, severity, milestone, owner, expiry for every accepted risk
- [ ] SSP, SAR, control inheritance statement, IL/CUI determination
- [ ] Continuous monitoring plan: scan cadence, log shipping/SIEM, alerting, IR runbook
- [ ] FIPS 140-3 cryptographic module statement (none claimed today)
- [ ] Accessibility (Section 508) conformance report for any user-facing deploy
- [ ] AI-specific evidence: model/data provenance, eval sets with pass/fail
      disclosure, HITL records, red-line compliance tests (see DOD-READINESS §4)

## Proposed ISCM cadence (once sponsored)
| Signal | Cadence | Source |
|---|---|---|
| SAST/SCA/secret/container scan | Every PR + nightly on main | Prepared devsecops workflow |
| SBOM + signing + provenance | Every release | Prepared sbom-signing workflow |
| DAST | Nightly vs staging | Prepared dast workflow |
| Dependabot + pip-audit triage | Weekly, SLA per SECURITY.md | Existing |
| POA&M review | Monthly | Owner → ISSM |
| Full control re-assessment | Per AO direction | AO/ISSM |
