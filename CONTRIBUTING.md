# Contributing to Ethos Aegis

## Repository map
This repo holds several distributions — know which one you are touching:

| Path | What it is | License |
|------|------------|---------|
| `python/` | `ethos-aegis` immune-architecture package (stdlib-only core) | MIT (`python/LICENSE`) |
| repo root | `ethos-aegis-governance` engine (`ethos_core`, `agents`, `graph`, `simulation`) | CC0-1.0 (`LICENSE`) |
| `sdk/` | Node / Python / Go / Rust SDKs | see each SDK |
| `docs/`, `assets/` | Documentation, briefs, brand and cell visuals | CC0-1.0 |
| `src/`, `scripts/` | Living-docs TypeScript scaffold (private, not published) | CC0-1.0 |

## Setup
- Python package: `cd python && pip install -e ".[dev,test]"` (Python >= 3.10)
- Governance engine: `pip install -e ".[dev]"` from the root (Python >= 3.12)
- Docs scaffold: `npm ci` (Node >= 22.12, see `.nvmrc`)

## Before opening a PR
1. Keep the change scoped; one concern per PR.
2. Add or update tests for behavior changes.
3. Run the relevant suite and paste the command + result in the PR:
   - `cd python && pytest tests/`
   - `pytest tests/` (root governance)
   - `npm run lint && npm test && npm run verify` (docs scaffold)
4. Never weaken tests, security controls, lint, type checks, or review gates.
5. No secrets in code, fixtures, or commits. Security reports go through
   [SECURITY.md](SECURITY.md), never a public issue.

## Pull requests
`main` is protected by review and CI. Do not merge your own PR without the
required checks green; do not rewrite protected history. See
[docs/PRODUCTION.md](docs/PRODUCTION.md) for the release checklist.
