# Production Phase 2 + 3 Groundwork

Measured on main, 2026-12-19. Synthetic status only; nothing here authorizes a tool call.

## Phase 2 — Test integrity (current state)
- CI Python job: matrix `["3.15"]` only; package declares `requires-python >=3.10`
  and classifiers 3.10–3.12. The claimed floor (3.10) is never tested in CI.
- Coverage: `fail_under = 0` in `python/pyproject.toml`; CI already emits
  `coverage-3.15.xml` + term-missing, so the floor can be set from a measured
  artifact value, ratcheted just under actual — never guessed.
- Test trees: `python/tests/` is the suite CI runs (33+ files at audit);
  root `tests/` holds 6 files not run by the Python job; root `test/` is empty
  of test files. Consolidation must preserve contract tests
  (e.g. `test_workflow_security_contracts.py`).
- Lint is non-blocking: ruff/mypy steps end in `|| true`.

### Phase 2 landing order
1. Read measured coverage from the CI artifact; set `fail_under` just under it.
2. Workflow edit (owner session / workflows permission): matrix
   `["3.10","3.11","3.12","3.15"]`, remove `|| true` from ruff/mypy.
3. Move or explicitly scope root `tests/`; delete empty `test/` only after
   reference check.

## Phase 3 — Supply chain (current state)
- 19 workflows; most actions pinned by tag, a few by SHA already.
- CI top-level `permissions: contents: read` is already least-privilege.
- HuludWatch exists in-repo (`python/ethos_aegis/agents/hulud_watch.py`,
  PR #549) but is not a CI gate.
- `SECURITY.md` contact domain differs from package author domain; confirm
  the monitored inbox before aligning.

### Phase 3 landing order
1. Workflow edit: HuludWatch scan job as a required check.
2. Pin every `uses:` to a full commit SHA (Dependabot github-actions
   updates keep pins fresh).
3. Enable secret scanning + push protection and private vulnerability
   reporting in repo settings (owner action).
4. Confirm SECURITY.md inbox, then align.
