"""Run isolated pytest sessions for the workspace and installed release wheels."""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import sphinx

ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "build/coverage"


def main():
    members = sorted(p.parent for p in ROOT.glob("packages/*/pyproject.toml"))
    suites = [ROOT / "tools", ROOT / "testing/sphinx-test-support", *members, ROOT / "testing/combined"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", choices=[s.name for s in suites])
    parser.add_argument("--kind", choices=["unit", "integration", "cli"])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--wheels", action="store_true")
    mode.add_argument("--parallel", action="store_true")
    mode.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    print(f"Python {sys.version.split()[0]}, Sphinx {sphinx.__version__}", flush=True)
    env = os.environ.copy()
    if args.coverage:
        COVERAGE.mkdir(parents=True, exist_ok=True)
        env.update(COVERAGE_FILE=str(COVERAGE / ".coverage"), COVERAGE_RCFILE=str(ROOT / "pyproject.toml"))
        subprocess.run([sys.executable, "-m", "coverage", "erase"], cwd=ROOT, env=env, check=True)
    failed = []
    ran = False
    for directory in suites:
        if args.package and directory.name != args.package:
            continue
        tests = Path("tests")
        if args.kind and not (directory.name == "tools" and args.kind == "unit"):
            tests /= args.kind
        if not any((directory / tests).rglob("test_*.py")):
            if not args.kind:
                raise SystemExit(f"No tests in {directory}")
            continue
        ran = True
        print(f"\n=== {directory.name} ===", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            cwd = directory
            if args.wheels and directory in members:
                cwd = Path(tmp)
                shutil.copy2(directory / "pyproject.toml", cwd)
                shutil.copytree(
                    directory / "tests", cwd / "tests", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
                )
            cmd = [sys.executable]
            if args.coverage and (directory in members or directory.name == "combined"):
                cmd += ["-m", "coverage", "run", "--parallel-mode"]
            cmd += ["-m", "pytest", "-q", str(tests)]
            # Avoid forking Sphinx processes inside a multi-threaded xdist worker.
            if args.parallel and directory.name != "combined":
                cmd += ["-n", "2"]
            if subprocess.run(cmd, cwd=cwd, env=env, check=False).returncode:
                failed.append(directory.name)
    if not ran:
        raise SystemExit("No tests matched the selection")
    if failed:
        raise SystemExit("Failed suites: " + ", ".join(failed))
    if args.coverage:
        for command in [
            ["combine", str(COVERAGE)],
            ["html", "-d", str(COVERAGE / "html")],
            ["xml", "-o", str(COVERAGE / "coverage.xml")],
            ["report"],
        ]:
            subprocess.run([sys.executable, "-m", "coverage", *command], cwd=ROOT, env=env, check=True)


if __name__ == "__main__":
    main()
