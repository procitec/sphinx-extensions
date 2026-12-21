"""Install each release artifact alone with its declared runtime dependencies."""

import argparse
import os
import subprocess
import sys
import tempfile
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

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


def check_license(wheel, source):
    """Ensure the release metadata and the bundled notice match the package."""
    expected = "MIT"
    notices = {"LICENSE"}
    if source.name == "sphinx-procitec-theme":
        expected = "LicenseRef-Procitec-Internal AND OFL-1.1"
        notices.update({"LICENSE.Inter", "LICENSE.logos"})
        license_text = (source / "LICENSE").read_text(encoding="utf-8")
        if (
            not license_text.startswith("PROCITEC Employee Use License")
            or "LicenseRef-Procitec-Internal" not in license_text
        ):
            raise SystemExit("Expected the proprietary PROCITEC theme license")
    if source.name == "sphinx-gherkinfile":
        expected = "MIT AND BSD-2-Clause-Patent"
        notices.add("LICENSE.sphinx-gherkin")
    with ZipFile(wheel) as archive:
        metadata = next(path for path in archive.namelist() if path.endswith(".dist-info/METADATA"))
        headers = BytesParser().parsebytes(archive.read(metadata), headersonly=True)
        if headers.get("License-Expression") != expected or not notices.issubset(headers.get_all("License-File", [])):
            raise SystemExit(f"{wheel.name} must declare {expected} and include {sorted(notices)}")
        for name in sorted(notices):
            notice = archive.read(metadata.removesuffix("METADATA") + "licenses/" + name).decode("utf-8")
            if notice.splitlines() != (source / name).read_text(encoding="utf-8").splitlines():
                raise SystemExit(f"{wheel.name} contains a different notice than {source / name}")


def check_wheels(dist):
    wheels = {}
    for package in sorted(ROOT.glob("packages/*/pyproject.toml")):
        module = package.parent.name.replace("-", "_")
        files = list(dist.glob(f"{module}-*.whl"))
        if len(files) != 1:
            raise SystemExit(f"Expected one wheel for {module} in {dist}, found {len(files)}")
        check_license(files[0], package.parent)
        wheels[module] = files[0]
    for module, wheel in wheels.items():
        print(f"Checking {wheel.name}", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / "venv"
            python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            subprocess.run(["uv", "venv", "--python", sys.executable, env], cwd=tmp, check=True)
            # A constraint chooses local dependencies only if the wheel actually requires it.
            constraints = Path(tmp) / "constraints.txt"
            constraints.write_text(
                "".join(f"{name} @ {wheels[name].as_uri()}\n" for name in ("gherkin_lint", "sphinx_autoimage")),
                encoding="utf-8",
            )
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
