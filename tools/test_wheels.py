"""Install each release artifact alone with its declared runtime dependencies."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, help="Reuse a clean wheel directory")
    dist = parser.parse_args().dist
    if dist:
        check_wheels(dist.resolve())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["uv", "build", "--all-packages", "--wheel", "--out-dir", tmp], cwd=ROOT, check=True)
            check_wheels(Path(tmp))


def check_wheels(dist):
    wheels = {}
    for package in sorted(ROOT.glob("packages/*/pyproject.toml")):
        module = package.parent.name.replace("-", "_")
        files = list(dist.glob(f"{module}-*.whl"))
        if len(files) != 1:
            raise SystemExit(f"Expected one wheel for {module} in {dist}, found {len(files)}")
        wheels[module] = files[0]
    for module, wheel in wheels.items():
        print(f"Checking {wheel.name}", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / "venv"
            python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            subprocess.run(["uv", "venv", "--python", sys.executable, env], cwd=tmp, check=True)
            # A constraint chooses the local linter only if the wheel actually requires it.
            constraints = Path(tmp) / "constraints.txt"
            constraints.write_text("gherkin-lint @ " + wheels["gherkin_lint"].as_uri() + "\n", encoding="utf-8")
            subprocess.run(["uv", "pip", "install", "--python", python, "-c", constraints, wheel], cwd=tmp, check=True)
            subprocess.run(["uv", "pip", "check", "--python", python], cwd=tmp, check=True)
            if module == "gherkin_lint":
                code = "from gherkin_lint.gherkin_lint import main; import importlib.util; assert importlib.util.find_spec('sphinx') is None"
            else:
                code = f"from {module} import setup; assert callable(setup)"
                if module == "sphinx_gherkin_feature":
                    code += "; import gherkin_lint.gherkin_lint"
            subprocess.run([python, "-I", "-c", code], cwd=tmp, check=True)


if __name__ == "__main__":
    main()
