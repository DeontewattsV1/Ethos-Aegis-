"""Guard: hash-pinned requirements must stay universal-resolution output.

Dependabot's pip updater regenerates requirements/*.txt without
``--universal``, dropping the python_full_version markers and the
<3.11/<3.12 backports (this turned main red on 2026-12-21 via the
ruff bump; repaired by regenerating with uv). This test fails with
the regeneration command named, on every Python leg, so a stripped
lockfile can never look like an ordinary dependency failure again.

Regenerate with:
    uv pip compile requirements/ci.in  --universal --python-version 3.10 \
        --generate-hashes --output-file requirements/ci.txt
    uv pip compile requirements/dev.in --universal --python-version 3.10 \
        --generate-hashes --output-file requirements/dev.txt
"""

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCKFILES = ["requirements/ci.txt", "requirements/dev.txt"]


@pytest.mark.parametrize("relpath", LOCKFILES)
def test_lockfile_is_universal_resolution(relpath: str) -> None:
    text = (REPO_ROOT / relpath).read_text(encoding="utf-8")
    header = "\n".join(text.splitlines()[:5])
    assert "--universal" in header, (
        f"{relpath} was not generated with --universal; regenerate it "
        "with uv pip compile --universal --python-version 3.10 "
        "--generate-hashes (see module docstring). Do not merge a "
        "Dependabot pip PR that strips the universal markers."
    )
    assert "python_full_version < '3.11'" in text, (
        f"{relpath} lost its <3.11 backport markers; regenerate "
        "universally (see module docstring)."
    )
    filelock_lines = [
        line for line in text.splitlines() if line.startswith("filelock==")
    ]
    assert any("< '3.11'" in line for line in filelock_lines), (
        f"{relpath} lost the filelock <3.11 pin; regenerate universally."
    )
    assert any(">= '3.11'" in line for line in filelock_lines), (
        f"{relpath} lost the filelock >=3.11 pin; regenerate universally."
    )
