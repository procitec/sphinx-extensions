import pytest
from check_sphinx import audit, compare
from packaging.specifiers import SpecifierSet

POLICY = SpecifierSet(">=7,<8.2.0")


@pytest.mark.parametrize(
    ("spec", "relation"),
    [
        ("<8.2,>=7.0", "equivalent"),
        (">=7", "broader"),
        (">=7.2,<8.2", "narrower or partially overlapping"),
        (">=7.2", "narrower or partially overlapping"),
        (">=8.2", "disjoint"),
        (">=7,!=8.0.*,<8.2", "narrower or partially overlapping"),
    ],
)
def test_ranges(spec, relation):
    assert compare(POLICY, SpecifierSet(spec)) == relation


def test_docs_only():
    data = {"project": {}, "dependency-groups": {"docs": ["Sphinx>=8.2"]}}
    missing, conflict = audit(data, POLICY)
    assert "wheel" in missing
    assert "disjoint" in conflict


def test_multiple_bounds():
    data = {"project": {"dependencies": ["sphinx>=7", "SPHINX<8.2", "requests"]}}
    assert not list(audit(data, POLICY))


def test_marker():
    data = {"project": {"dependencies": ["sphinx>=7; python_version<'3.13'"]}}
    assert "conditional" in next(audit(data, POLICY))


def test_member_minimum_within_workspace():
    data = {"project": {"dependencies": ["Sphinx>=7.2,<10"]}}
    assert not list(audit(data, SpecifierSet("<10"), "8.1.3"))
    assert "excludes" in next(audit(data, SpecifierSet("<10"), "7.1"))
