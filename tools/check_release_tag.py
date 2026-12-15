"""Check release tags against the committed distribution metadata without editing it."""

import argparse
import os
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"v(?P<version>[0-9]{2}\.[1-9][0-9]*(?:\.[1-9][0-9]*)?)(?:-(?P<package>[a-z0-9]+(?:-[a-z0-9]+)*))?")


def read_versions(root: Path) -> dict[str, str]:
    versions = {}
    for path in sorted(root.glob("packages/*/pyproject.toml")):
        with path.open("rb") as stream:
            project = tomllib.load(stream)["project"]
        name = project["name"]
        if name in versions:
            raise ValueError(f"Duplicate distribution name {name!r} in {path}")
        versions[name] = project["version"]
    if not versions:
        raise ValueError("No release packages found under packages/")
    return versions


def validate(tag: str, versions: dict[str, str]) -> None:
    match = TAG.fullmatch(tag)
    if not match or (match["version"].count(".") == 2) != bool(match["package"]):
        raise ValueError(f"Invalid tag {tag!r}. Expected v26.4 or v26.4.1-sphinx-gherkinfile.")
    name = match["package"]
    if name and name not in versions:
        raise ValueError(f"Unknown package {name!r}. Choose from {', '.join(sorted(versions))}.")
    expected = match["version"]
    targets = [name] if name else sorted(versions)
    mismatches = [f"{key}={versions[key]}" for key in targets if versions[key] != expected]
    if mismatches:
        raise ValueError(f"{tag} requires version {expected}. Found {', '.join(mismatches)}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", nargs="?", default=os.getenv("GITHUB_REF_NAME"))
    args = parser.parse_args()
    if not args.tag:
        parser.error("Provide a release tag.")
    try:
        versions = read_versions(ROOT)
        validate(args.tag, versions)
    except (ValueError, KeyError) as error:
        parser.error(str(error))
    print(f"Valid release tag {args.tag}")
    for name, version in versions.items():
        print(f"  {name} {version}")


if __name__ == "__main__":
    main()
