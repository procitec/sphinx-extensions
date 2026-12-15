"""Run each suite from its own project directory with the shared interpreter."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import sphinx

ROOT = Path(__file__).resolve().parents[1]


def main():
    print(f"Python {sys.version.split()[0]}, Sphinx {sphinx.__version__}", flush=True)
    failed = []
    members = sorted(p.parent for p in ROOT.glob("packages/*/pyproject.toml"))
    if not members:
        raise SystemExit("No extension packages found")
    for directory in [ROOT / "tools", *members]:
        print(f"\n=== {directory.name} ===", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            cwd = directory
            if "--wheels" in sys.argv and directory.name != "tools":
                # Keep flat-layout source packages off pytest's import path.
                cwd = Path(tmp)
                shutil.copy2(directory / "pyproject.toml", cwd)
                shutil.copytree(
                    directory / "tests",
                    cwd / "tests",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                )
            result = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], check=False, cwd=cwd)
            if result.returncode:
                failed.append(directory.name)
    if failed:
        raise SystemExit("Failed suites: " + ", ".join(failed))


if __name__ == "__main__":
    main()
