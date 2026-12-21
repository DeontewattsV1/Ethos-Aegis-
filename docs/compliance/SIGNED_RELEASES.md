# Signed releases

Starting with the first release cut after this document landed, every Ethos Aegis release is signed. The signing is done by the [SBOM + Signing + Provenance workflow](../../.github/workflows/sbom-signing.yml) when a release is published (or when it is run manually for an existing release tag). There is no long-lived signing key to leak or rotate: signatures are made keylessly with [Sigstore cosign](https://docs.sigstore.dev/cosign/signing/overview/), using the GitHub Actions OIDC identity of the workflow run, and are recorded in the public Rekor transparency log. Each signed artifact is also covered by a [SLSA build provenance attestation](https://slsa.dev/spec/v1.0/provenance) generated with `actions/attest-build-provenance`.

Older releases published before this pipeline existed, including `v1.0.0`, are not retroactively signed and are not modified.

## What is attached to each release

| Asset | What it is |
| --- | --- |
| `ethos-aegis-<tag>.tar.gz` | Source archive of the tagged commit |
| `sbom-python.cdx.json` | CycloneDX SBOM of the Python environment |
| `sbom-source.cdx.json` | CycloneDX SBOM of the source tree (Syft) |
| `release-manifest.json` | Tag, commit, generation time, and SHA-256 of the archive and SBOMs |
| `SHA256SUMS.txt` | SHA-256 checksums for the archive, SBOMs, and manifest |
| `<asset>.sigstore.json` | Cosign bundle (signature, certificate, transparency-log entry) for each asset above |
| `<asset>.sig` / `<asset>.pem` | Detached cosign signature and signing certificate for each asset above |

## Verify a download

Download the assets for the release you want from the [releases page](https://github.com/DeontewattsV1/Ethos-Aegis-/releases), then run these checks in the download directory. Replace `v1.0.1` with the tag you downloaded.

### 1. Checksums

```bash
sha256sum --check SHA256SUMS.txt
```

Every line should report `OK`.

### 2. Cosign signature (keyless)

```bash
cosign verify-blob ethos-aegis-v1.0.1.tar.gz \
  --bundle ethos-aegis-v1.0.1.tar.gz.sigstore.json \
  --certificate-identity-regexp 'https://github.com/DeontewattsV1/Ethos-Aegis-/\.github/workflows/sbom-signing\.yml@refs/(tags/v.*|heads/main)' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

A successful check prints `Verified OK`. The same command works for `sbom-python.cdx.json`, `sbom-source.cdx.json`, `release-manifest.json`, and `SHA256SUMS.txt` with their matching `.sigstore.json` bundles. The identity check matters: it proves the artifact was signed by this repository's release workflow, not merely by some Sigstore identity.

### 3. Build provenance attestation

```bash
gh attestation verify ethos-aegis-v1.0.1.tar.gz --repo DeontewattsV1/Ethos-Aegis-
```

This checks the SLSA provenance attestation for the archive against GitHub's attestation store and shows which workflow and commit produced it. The SBOMs, manifest, and checksums file are attested the same way.

If any of these checks fail, do not use the download; please report it privately as described in [SECURITY.md](../../SECURITY.md).
