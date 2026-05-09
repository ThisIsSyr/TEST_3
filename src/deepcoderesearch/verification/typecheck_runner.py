from __future__ import annotations

import subprocess
from pathlib import Path


def run_pyright_stub(repo_path: Path) -> tuple[bool, str]:
    """Placeholder for pyright/mypy; returns skipped message if binaries missing."""

    try:
        proc = subprocess.run(
            ["python", "-m", "mypy", str(repo_path)],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=180,
        )
        ok = proc.returncode == 0
        return ok, proc.stdout + proc.stderr
    except FileNotFoundError:
        return True, "mypy not installed; skipped"
    except subprocess.TimeoutExpired:
        return False, "mypy timeout"
