"""Validate release generations against tags on the current first-parent line."""

import argparse
import re
import subprocess
import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]
FIRST_GENERATION = 27  # Earlier tags predate this release scheme.
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = rf"[1-9][0-9]*\.{NUMBER}\.{NUMBER}"
TAG = re.compile(rf"v(?P<version>{VERSION})(?:-(?P<package>[a-z0-9]+(?:-[a-z0-9]+)*))?")


def git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def release_tag(tag):
    match = TAG.fullmatch(tag)
    if not match:
        raise ValueError(f"Invalid tag {tag!r}")
    version, package = match.groups()
    if bool(package) == version.endswith(".0.0"):
        raise ValueError(f"Invalid tag {tag!r}: use vG.0.0 or vG.F.P-package")
    return version, package


def reference(root, candidate=None, base=None):
    if base:
        release_tag(base)
        return git(root, "rev-parse", "--verify", f"refs/tags/{base}^{{commit}}"), base
    if not (root / ".git").exists():
        print("Source archive without Git history: checking local metadata only.")
        return None
    if git(root, "rev-parse", "--is-shallow-repository") == "true":
        raise ValueError("Full Git history and release tags required. Fetch the complete history first.")
    tags = {}
    refs = git(root, "for-each-ref", "--format=%(refname:strip=2) %(objectname) %(*objectname)", "refs/tags/v*")
    for line in refs.splitlines():
        name, *objects = line.split()
        match = TAG.fullmatch(name)
        if not match:
            continue
        version, package = match.groups()
        if Version(version).major < FIRST_GENERATION or bool(package) == version.endswith(".0.0"):
            continue
        # The peeled object is present for annotated tags only.
        tags.setdefault(objects[-1], []).append(name)
    if not tags:
        return None
    for i, commit in enumerate(git(root, "rev-list", "--first-parent", "HEAD").splitlines()):
        names = tags.get(commit, [])
        if i == 0 and candidate in names:
            continue
        if names:
            return commit, names[0]
    return None


def policy(config):
    project = config["project"]
    result = {"python": SpecifierSet(project["requires-python"])}
    for item in project["dependencies"]:
        req = Requirement(item)
        if canonicalize_name(req.name) == "sphinx":
            if req.marker or req.url or not req.specifier:
                raise ValueError("Expected an unconditional Sphinx range")
            result["sphinx"] = req.specifier
    if "sphinx" not in result:
        raise ValueError("Missing Sphinx policy")
    return result


def compare_policy(old, new):
    previous, current = policy(old), policy(new)
    breaking = []
    for name in sorted(previous.keys() | current.keys()):
        before, after = previous.get(name, SpecifierSet()), current.get(name, SpecifierSet())
        if after.is_unsatisfiable():
            raise ValueError(f"Empty range for {name}: {after}")
        if before == after:
            continue
        narrowed = not before.is_subset(after)
        print(f"{name}: {before or '*'} -> {after or '*'}", "BREAKING" if narrowed else "compatible")
        if narrowed:
            breaking.append(name)
    return breaking


def members(root):
    paths = {}
    for path in sorted(root.glob("packages/*/pyproject.toml")):
        project = tomllib.loads(path.read_text(encoding="utf-8"))["project"]
        name = canonicalize_name(project["name"])
        if name in paths:
            raise ValueError(f"Duplicate distribution {name}")
        paths[name] = path
    if not paths:
        raise ValueError("No packages found")
    return paths


def versions(root):
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    version = data["project"]["version"]
    if not re.fullmatch(r"[1-9][0-9]*\.0\.0", version):
        raise ValueError("Expected workspace version GENERATION.0.0")
    if Version(version).major < FIRST_GENERATION:
        raise ValueError(f"Minimum generation is {FIRST_GENERATION}")
    result = {}
    for name, path in members(root).items():
        value = tomllib.loads(path.read_text(encoding="utf-8"))["project"]["version"]
        if not re.fullmatch(VERSION, value) or Version(value).major != Version(version).major:
            raise ValueError(f"{name}: {value} must match workspace generation {Version(version).major}")
        result[name] = value
    return data, result


def validate(tag, packages):
    expected, name = release_tag(tag)
    if name and name not in packages:
        raise ValueError(f"Unknown package {name}")
    targets = [name] if name else sorted(packages)
    errors = [f"{key}={packages[key]}" for key in targets if packages[key] != expected]
    if errors:
        raise ValueError(f"{tag} requires {expected}. Found {', '.join(errors)}.")


def check(root, tag=None, base=None):
    data, packages = versions(root)
    current = Version(data["project"]["version"])
    print(f"Workspace {current}")
    if tag:
        validate(tag, packages)
    ref = reference(root, tag, base)
    if not ref:
        if tag and (root / ".git").exists() and release_tag(tag)[1]:
            raise ValueError("Publish a generation tag before individual package releases")
        print("No previous generation tag. Initial baseline.")
        return
    commit, label = ref
    print(f"Reference: {label} ({commit[:12]})")
    old = tomllib.loads(git(root, "show", f"{commit}:pyproject.toml"))
    previous = Version(old["project"]["version"])
    if previous.major != Version(release_tag(label)[0]).major or previous.release != (previous.major, 0, 0):
        raise ValueError(f"Inconsistent root version at {label}")
    if current < previous:
        raise ValueError("Workspace generation cannot decrease")
    breaks = compare_policy(old, data)
    if current > previous:
        if set(packages.values()) != {str(current)} or (tag and tag != f"v{current}"):
            raise ValueError(f"Start the generation with v{current} and reset all packages to {current}")
        return
    if breaks:
        raise ValueError("Generation update required for " + ", ".join(breaks))
    if tag and not release_tag(tag)[1]:
        raise ValueError("This generation has already been released")
    paths = git(root, "ls-tree", "-r", "--name-only", commit, "--", "packages").splitlines()
    for path in paths:
        if not re.fullmatch("packages/[^/]+/pyproject.toml", path):
            continue
        project = tomllib.loads(git(root, "show", f"{commit}:{path}"))["project"]
        name = canonicalize_name(project["name"])
        if name not in packages:
            raise ValueError(f"Removing {name} requires a new generation")
        before, after = Version(project["version"]), Version(packages[name])
        if after < before or (tag and name == release_tag(tag)[1] and after == before):
            raise ValueError(f"{name}: expected an increase from {before}, got {after}")


def bump(root, action, package):
    config, values = versions(root)
    paths = members(root)
    if action == "generation":
        version = f"{Version(config['project']['version']).major + 1}.0.0"
        updates = dict.fromkeys([root / "pyproject.toml", *paths.values()], version)
    else:
        name = canonicalize_name(package)
        if name not in paths:
            raise ValueError(f"Unknown package {package}")
        major, minor, patch = Version(values[name]).release
        version = f"{major}.{minor + 1}.0" if action == "minor" else f"{major}.{minor}.{patch + 1}"
        updates = {paths[name]: version}
    lock = root / "uv.lock"
    original = {path: path.read_bytes() for path in [*updates, lock]}
    try:
        for path, target in updates.items():
            text = original[path].decode()
            old = tomllib.loads(text)["project"]["version"]
            changed, count = re.subn(rf'(?m)^(version\s*=\s*"){re.escape(old)}"', rf'\g<1>{target}"', text)
            if count != 1 or tomllib.loads(changed)["project"]["version"] != target:
                raise ValueError(f"Cannot safely update {path}")
            path.write_bytes(changed.encode())
        # Prime only local version entries, then let uv verify or re-resolve
        # the lock. A version-only bump works without registry access.
        locked = original[lock].decode()
        for path, target in updates.items():
            name = canonicalize_name(tomllib.loads(original[path].decode())["project"]["name"])
            locked = re.sub(
                rf'(?m)^(name = "{re.escape(name)}"\r?\nversion = ")[^"]+("\r?\nsource = {{ (?:editable|virtual) = )',
                rf"\g<1>{target}\g<2>",
                locked,
            )
        lock.write_bytes(locked.encode())
        subprocess.run(["uv", "lock"], cwd=root, check=True)
    except (Exception, KeyboardInterrupt):
        for path, content in original.items():
            path.write_bytes(content)
        raise
    print(f"Updated {len(updates)} project(s) to {version}. Review the diff before committing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--tag")
    group.add_argument("--versions", action="store_true")
    group.add_argument("--generation", action="store_true")
    group.add_argument("--minor")
    group.add_argument("--patch")
    args = parser.parse_args()
    try:
        if args.versions:
            data, packages = versions(ROOT)
            print("Workspace", data["project"]["version"])
            for name, value in packages.items():
                print(name, value)
        elif args.generation or args.minor or args.patch:
            bump(
                ROOT, "generation" if args.generation else "minor" if args.minor else "patch", args.minor or args.patch
            )
        else:
            check(ROOT, args.tag, args.base)
            print("Generation check passed.")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
