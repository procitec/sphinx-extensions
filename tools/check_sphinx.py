# /// script
# requires-python = ">=3.13"
# dependencies = ["packaging==26.4"]
# ///
"""Report Sphinx compatibility before uv attempts to resolve the workspace."""

import argparse
import os
import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet

ROOT = Path(__file__).resolve().parents[1]


def constraints(entries):
    result = []
    for entry in entries:
        if isinstance(entry, str):
            req = Requirement(entry)
            if req.name.lower() == "sphinx":
                result.append(req)
    return result


def compare(policy, specs):
    if policy.is_disjoint(specs):
        return "disjoint"
    if not policy.is_subset(specs):
        return "narrower or partially overlapping"
    if not specs.is_subset(policy):
        return "broader"
    return "equivalent"


def audit(data, policy, version=None):
    project = data["project"]
    sections = {"project.dependencies": project.get("dependencies", [])}
    for prefix, groups in [
        ("dependency-groups", data.get("dependency-groups", {})),
        ("project.optional-dependencies", project.get("optional-dependencies", {})),
    ]:
        sections.update({f"{prefix}.{k}": v for k, v in groups.items()})
    for section, entries in sections.items():
        specs = SpecifierSet()
        found = False
        for req in constraints(entries):
            if req.marker or req.url:
                yield f"{section}: review conditional or URL requirement {req}"
                continue
            specs &= req.specifier
            found = True
        if found:
            relation = compare(policy, specs)
            if not specs.is_subset(policy):
                yield f"{section}: Sphinx{specs or ' (unbounded)'} is {relation} vs Sphinx{policy}"
            if version and not specs.contains(version):
                yield f"{section}: Sphinx{specs} excludes matrix version {version}"
        elif section == "project.dependencies":
            yield "no unconditional Sphinx version requirement in wheel dependencies"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", help="Check a resolved Sphinx matrix version")
    args = parser.parse_args()
    root = tomllib.loads((ROOT / "pyproject.toml").read_text())
    (req,) = constraints(root["project"]["dependencies"])
    if req.marker or req.url or not req.specifier or req.specifier.is_unsatisfiable():
        raise ValueError("Expected one unconditional, satisfiable root Sphinx range")
    print(f"Workspace: Sphinx{req.specifier}")
    workspace = root["tool"]["uv"]["workspace"]
    paths = {p for pattern in workspace["members"] for p in ROOT.glob(pattern)}
    for pattern in workspace.get("exclude", []):
        paths.difference_update(ROOT.glob(pattern))
    for member in sorted(paths):
        path = member / "pyproject.toml"
        if not path.exists():
            continue
        data = tomllib.loads(path.read_text())
        if data["project"]["name"] in root["tool"]["sphinx-policy"]["exclude"]:
            continue
        warnings = list(audit(data, req.specifier, args.version))
        print(data["project"]["name"], "OK" if not warnings else "")
        for warning in warnings:
            prefix = "WARNING: "
            if os.getenv("GITHUB_ACTIONS") == "true":
                prefix = f"::warning file={path.relative_to(ROOT).as_posix()}::"
            print(prefix + data["project"]["name"] + ": " + warning)


if __name__ == "__main__":
    main()
