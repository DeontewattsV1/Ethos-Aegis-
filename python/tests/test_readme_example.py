"""Keep the launch example and both README fences identical to a real run."""
import subprocess
import sys
from pathlib import Path


def test_readme_script_and_transcript(tmp_path):
    root = Path(__file__).resolve().parents[2]
    readme = (root / "README.md").read_text(encoding="utf-8")
    script = root / "examples/quickstart.py"
    source = script.read_text(encoding="utf-8").strip()
    assert f"```python\n{source}\n```" in readme
    # Test from a separate directory with the installed package.
    result = subprocess.run(
        [sys.executable, str(script)], cwd=tmp_path, capture_output=True,
        text=True, timeout=30, check=True,
    )
    assert not result.stderr
    assert f"```text\n{result.stdout.strip()}\n```" in readme
    assert result.stdout.splitlines() == [
        "first GRAVE False 0", "repeat GRAVE False 1", "control VOID True 0",
    ]
