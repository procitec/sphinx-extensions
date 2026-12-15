import pytest
from check_release_tag import main, read_versions, validate


def test_common_release():
    validate("v26.4", {"gherkin-lint": "26.4", "sphinx-gherkinfile": "26.4"})


def test_common_release_reports_every_mismatch():
    with pytest.raises(ValueError, match=r"gherkin-lint=26\.4\.1, sphinx-autoimage=26\.4\.2"):
        validate("v26.5", {"sphinx-autoimage": "26.4.2", "gherkin-lint": "26.4.1"})


@pytest.mark.parametrize("name", ["sphinx-gherkinfile", "sphinx-gherkin-feature", "gherkin-lint"])
def test_independent_patch(name):
    validate(f"v26.10.12-{name}", {name: "26.10.12", "sphinx-autoimage": "26.10.3"})


@pytest.mark.parametrize(
    "tag",
    [
        "extensions-26.4",
        "26.4",
        "v26.4.1",
        "v26.4-sphinx-autoimage",
        "v26.04",
        "v26.4.0-sphinx-autoimage",
        "v26.4.01-sphinx-autoimage",
        "v26.4.1-",
        "v26.4/foo",
    ],
)
def test_invalid_syntax(tag):
    with pytest.raises(ValueError, match="Invalid tag"):
        validate(tag, {"sphinx-autoimage": "26.4"})


def test_unknown_distribution():
    with pytest.raises(ValueError, match="Unknown package"):
        validate("v26.4.1-sphinx-test-support", {"sphinx-autoimage": "26.4.1"})


def test_patch_must_match_named_distribution():
    with pytest.raises(ValueError, match=r"gherkin-lint=26\.4"):
        validate("v26.4.1-gherkin-lint", {"gherkin-lint": "26.4", "sphinx-autoimage": "26.4.1"})


def test_github_tag_reads_only_release_metadata(tmp_path, monkeypatch, capsys):
    for directory in ["packages/example", "testing/helper", "."]:
        path = tmp_path / directory / "pyproject.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'[project]\nname = "{path.parent.name}"\nversion = "26.4.1"\n', encoding="utf-8")
    assert read_versions(tmp_path) == {"example": "26.4.1"}
    monkeypatch.setattr("check_release_tag.ROOT", tmp_path)
    monkeypatch.setattr("sys.argv", ["check_release_tag.py"])
    monkeypatch.setenv("GITHUB_REF_NAME", "v26.4.1-example")
    main()
    assert "Valid release tag v26.4.1-example" in capsys.readouterr().out
