from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CommandResult:
    ok: bool
    output: str
    exit_code: int = 0


class TestRunner:
    __test__ = False  # prevent pytest from collecting this helper as a test class

    def __init__(self, timeout: float = 180.0) -> None:
        self.timeout = timeout

    def run_pytest(self, repo_path: Path) -> CommandResult:
        cmd = ["python", "-m", "pytest", "-q", str(repo_path)]
        return self._run(cmd, cwd=repo_path)

    def run_import_smoke(self, repo_path: Path) -> CommandResult:
        script = (
            "import importlib.util, pathlib,sys\n"
            f"p=pathlib.Path(r'{repo_path.resolve()}')\n"
            "sys.path.insert(0,str(p))\n"
            'print("smoke_paths", [x for x in p.rglob(\"*.py\")][:5])\n'
        )
        cmd = ["python", "-c", script]
        return self._run(cmd, cwd=repo_path)

    def run_ruff(self, repo_path: Path) -> CommandResult:
        cmd = ["python", "-m", "ruff", "check", str(repo_path)]
        return self._run(cmd, cwd=repo_path)

    def _run(self, cmd: list[str], cwd: Path) -> CommandResult:
        try:
            proc = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
        except FileNotFoundError as e:
            return CommandResult(ok=False, output=str(e), exit_code=127)
        except subprocess.TimeoutExpired:
            return CommandResult(ok=False, output="Timeout", exit_code=124)
        out = (proc.stdout or "") + (proc.stderr or "")
        return CommandResult(ok=proc.returncode == 0, output=out, exit_code=proc.returncode)
