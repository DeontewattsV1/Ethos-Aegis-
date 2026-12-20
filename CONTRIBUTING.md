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

## Windows setup

The suite runs on Windows in CI (`windows-latest`, Python 3.15). To reproduce it
locally in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
cd python
python -m pip install --upgrade pip
python -m pip install -e ".[dev,test]"
python -m pytest tests/ -q
python ..\examples\quickstart.py
```

Notes that save time on Windows:

- `.gitattributes` sets `eol=lf` for text files, so a normal checkout is already
  LF. Do not add `core.autocrlf=input` on top of it; that rewrites files the
  repository deliberately stores as LF.
- If checkout fails on long paths, enable them once in an elevated shell:
  `git config --system core.longpaths true`.
- `make` and the Bash helpers are not part of the Windows path. Use the `python -m`
  commands above; they are what CI runs.
- The `windows_paths` CI job rejects tracked filenames that Windows cannot
  check out: `<>:"\|?*`, control characters, trailing spaces or dots, and
  reserved device names such as `CON` or `LPT1`. Name new files accordingly.
- The Windows job runs `tests/private_shield/`, the quickstart, and the
  homoglyph/zero-width/vitality regression files. If a change touches path
  handling, run all three locally before pushing.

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
