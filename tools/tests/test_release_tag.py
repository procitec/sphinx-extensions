import importlib.util
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "check_release_tag.py"
spec = importlib.util.spec_from_file_location("release", SCRIPT)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
G = release.FIRST_GENERATION


def command(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def write(root, major, minor=0, python=">=3.13"):
    member = root / "packages" / "example"
    member.mkdir(parents=True, exist_ok=True)
    (member / "pyproject.toml").write_text(
        f'[project]\nname="Example_Tool"\nversion="{major}.{minor}.0"\n', encoding="utf-8"
    )
    (root / "pyproject.toml").write_text(
        f'[project]\nversion="{major}.0.0"\nrequires-python="{python}"\ndependencies=["sphinx>=7.2,<10"]\n'
        '[tool.uv]\nconstraint-dependencies=["sphinx>=7.2,<10", "pytest>=8"]\n'
        '[tool.ubreq.external-tools]\nubc-min-version="0.41.0"\n'
        '[tool.ubreq.members.example-tool]\nruntime=["sphinx"]\n',
        encoding="utf-8",
    )


@pytest.fixture
def repo(tmp_path):
    command(tmp_path, "init", "-b", "main")
    command(tmp_path, "config", "user.email", "ci@example.org")
    command(tmp_path, "config", "user.name", "CI")
    command(tmp_path, "config", "commit.gpgsign", "false")
    command(tmp_path, "config", "tag.gpgsign", "false")
    write(tmp_path, G)
    command(tmp_path, "add", ".")
    command(tmp_path, "commit", "-m", "baseline")
    command(tmp_path, "tag", "-a", f"v{G}.0.0", "-m", "initial")
    return tmp_path


def test_generation(repo):
    release.check(repo, f"v{G}.0.0")
    write(repo, G, python=">=3.14")
    with pytest.raises(ValueError, match="Generation update"):
        release.check(repo)
    write(repo, G + 1, python=">=3.14")
    release.check(repo, f"v{G + 1}.0.0")
    write(repo, G + 1, minor=1)
    with pytest.raises(ValueError, match="reset"):
        release.check(repo)


def test_package_tag(repo):
    write(repo, G, 1)
    command(repo, "commit", "-am", "feature")
    tag = f"v{G}.1.0-example-tool"
    command(repo, "tag", tag)
    assert release.reference(repo, tag)[1] == f"v{G}.0.0"
    assert release.reference(repo)[1] == tag
    release.check(repo, tag)
    release.check(repo, base=f"v{G}.0.0")
    write(repo, G)
    with pytest.raises(ValueError, match="increase"):
        release.check(repo)


def test_first_parent(repo):
    command(repo, "checkout", "-b", "maintenance")
    command(repo, "commit", "--allow-empty", "-m", "patch")
    command(repo, "tag", f"v{G}.0.1-example-tool")
    command(repo, "checkout", "main")
    command(repo, "merge", "--no-ff", "maintenance", "-m", "merge")
    assert release.reference(repo)[1] == f"v{G}.0.0"


@pytest.mark.parametrize("tag", ["v27.0", "v27.01.0", "v27.0.0-example", "v27.1.0", "27.0.0", "v27.0.1-", "v27.1.1/a"])
def test_invalid_tag(tag):
    with pytest.raises(ValueError, match="Invalid tag"):
        release.release_tag(tag)


def test_package_validation():
    release.validate("v27.0.1-example", {"example": "27.0.1", "other": "27.1.0"})
    with pytest.raises(ValueError, match="Unknown package"):
        release.validate("v27.0.1-unknown", {"example": "27.0.1"})
    with pytest.raises(ValueError, match="requires"):
        release.validate("v27.0.0", {"example": "27.0.1"})


def test_compatible_extension(repo):
    write(repo, G, python=">=3.12")
    release.check(repo)
    f = repo / "pyproject.toml"
    f.write_text(f.read_text().replace(">=7.2,<10", ">=7.2.0,<11").replace("pytest>=8", "pytest>=9"))
    release.check(repo)
    f.write_text(f.read_text().replace(">=7.2.0,<11", ">=8,<11"))
    with pytest.raises(ValueError, match="sphinx"):
        release.check(repo)
