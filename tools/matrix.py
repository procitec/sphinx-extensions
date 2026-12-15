"""Install and test release wheels in fresh environments for each Sphinx line."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {"7": "==7.*", "8.1.3": "==8.1.3", "8": "==8.*", "9": "==9.*"}


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def test_target(target, wheels):
    with tempfile.TemporaryDirectory(prefix="sphinx-matrix-") as tmp:
        env = Path(tmp) / "venv"
        python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        print(f"Testing Sphinx{TARGETS[target]} with {sys.executable}", flush=True)
        run("uv", "venv", "--python", sys.executable, env)
        # Resolve Sphinx separately so a member cannot force a silent downgrade.
        run(
            "uv",
            "pip",
            "install",
            "--python",
            python,
            "--refresh-package",
            "sphinx",
            "--no-deps",
            "--prerelease",
            "disallow",
            "Sphinx" + TARGETS[target],
            "packaging==26.4",
        )
        version = subprocess.check_output(
            [
                python,
                "-c",
                "from importlib.metadata import version;print(version('sphinx'))",
            ],
            text=True,
        ).strip()
        # Keep the preflight isolated when several Python versions run concurrently.
        run(python, "-I", ROOT / "tools/check_sphinx.py", "--version", version)
        run(
            "uv",
            "pip",
            "install",
            "--python",
            python,
            "Sphinx==" + version,
            "pytest>=8",
            ROOT / "testing/sphinx-test-support",
            "pytest-xdist>=3.5",
            "pyparsing!=3.0.4",
            "packaging==26.4",
            *wheels,
        )
        run("uv", "pip", "check", "--python", python)
        run(python, "-I", ROOT / "tools/test_all.py", "--wheels")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("--dist", type=Path, help="Reuse an existing wheel directory")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        dist = args.dist.resolve() if args.dist else Path(tmp)
        if not args.dist:
            run("uv", "build", "--wheel", "--all-packages", "--out-dir", dist)
        wheels = sorted(dist.glob("*.whl"))
        if len(wheels) != len(list(ROOT.glob("packages/*/pyproject.toml"))):
            raise SystemExit("Expected one wheel per package. Use a clean wheel directory.")
        failed = []
        for target in [args.target] if args.target else TARGETS:
            try:
                test_target(target, wheels)
            except subprocess.CalledProcessError as exc:
                print(exc, file=sys.stderr)
                failed.append(target)
        if failed:
            raise SystemExit("Failed Sphinx targets: " + ", ".join(failed))


if __name__ == "__main__":
    main()
