# Licensing, per distribution

Ethos Aegis is several distributions in one repository, and they do not all
carry the same license. This page states what the license files in the repo
actually say, component by component. It does not add, remove, or reinterpret
any grant; where the files are ambiguous, that is flagged at the bottom for
the owner rather than resolved here.

## The table

| Component | Path | License | Source of truth | Commercial use |
|---|---|---|---|---|
| Governance engine (`ethos-aegis-governance`) | repo root (`ethos_core/`, `agents/`, `graph/`, `simulation/`) | CC0-1.0 | Root `LICENSE`; `license = "CC0-1.0"` in root `pyproject.toml` | Permitted under CC0; no payment or permission needed |
| Immune core (`ethos-aegis`) | `python/` | MIT | `python/LICENSE`; `license = "MIT"` in `python/pyproject.toml` | Permitted under MIT; keep the copyright and permission notice |
| Node SDK | `sdk/node/` | MIT | `sdk/node/LICENSE`; `"license": "MIT"` in `sdk/node/package.json` | Permitted under MIT, with notice |
| Python SDK | `sdk/python/` | MIT | `sdk/python/LICENSE`; license text in `sdk/python/pyproject.toml` | Permitted under MIT, with notice |
| Go SDK | `sdk/go/` | MIT | `sdk/go/LICENSE` | Permitted under MIT, with notice |
| Rust SDK | `sdk/rust/` | MIT | `sdk/rust/LICENSE`; `license = "MIT"` in `sdk/rust/Cargo.toml` | Permitted under MIT, with notice |
| Docs scaffold (`ethos-aegis-docs`, private/unpublished) | repo root `package.json` | CC0-1.0 | `"license": "CC0-1.0"` in root `package.json` | Permitted under CC0 |
| Documentation, atlas, brand and cell visuals | `docs/`, `assets/` | CC0-1.0 | Root `LICENSE` (see flag 1 below) | Permitted under CC0 |
| Docker image (`ghcr.io/deontewattsv1/ethos-aegis`) | root `Dockerfile` | MIT (it packages the Node SDK) | `org.opencontainers.image.licenses="MIT"` label in `Dockerfile` | Permitted under MIT, with notice |
| Optional commercial services | — | Not a license | `LICENSE_COMMERCIAL.md` | See below |

Copyright holder named in the license files: Deonté O'dell Watts /
GoodShyt Group Inc.

`CITATION.cff` describes the repository as a whole and lists both
licenses (`CC0-1.0` and `MIT`), with a comment in that file stating the
component scope above. The Citation File Format schema reads a license
list as alternatives, so that comment and this page -- not a choice
between the two for the same component -- state how the licenses apply.

## The commercial path, plainly

There is currently **nothing to buy and no commercial license to obtain**:
every component above is already usable commercially under its stated
license. [`LICENSE_COMMERCIAL.md`](../LICENSE_COMMERCIAL.md) is a
prospective policy draft for *optional future services* (support, hosted
offerings, future proprietary add-ons). By its own terms it "does not
restrict, revoke, or replace rights already granted to recipients of public
code" and creates no active subscription or service agreement. If paid
services launch later, they will be additive; they cannot retroactively
narrow the CC0/MIT grants already made. Older valid grants are not rescinded.

## Third-party material

Assessment wrappers integrate independently maintained tools (Sherlock,
Ghidra, mitmproxy, TruffleHog, ESP32 Marauder). Upstream source and
executables are not redistributed here; their licenses remain their own.
See [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

## Flags for the owner (not resolved here)

1. **Scope of the root CC0.** The root `LICENSE` is CC0-1.0 for the
   repository, while `python/` and each SDK carry their own MIT `LICENSE`.
   The natural reading — a subdirectory's own license governs that
   subdirectory — is what the README table and this page state, but the
   root file does not say so explicitly. One sentence in the root
   `LICENSE` preamble naming the MIT subdirectories would remove all doubt.
2. **README SDK row.** The README table says SDKs are "see each SDK";
   each SDK is in fact MIT (table above). The README now links here, but
   the owner may prefer the table cell to just say MIT.
