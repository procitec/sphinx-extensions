import pytest


def test_inline(sphinx_build):
    result = sphinx_build(rst="Title\n=====\n\n**bold**")
    assert result.one("strong").text == "bold"
    assert "bold" in result.doctree().astext()
    with pytest.raises(AssertionError, match="Expected one"):
        result.one("table")


def test_unexpected_warning_fails(sphinx_build):
    with pytest.raises(AssertionError, match="Unexpected Sphinx"):
        sphinx_build(rst=":ref:`undefined-label`")


def test_expected_warning(sphinx_build):
    sphinx_build(rst=":ref:`undefined-label`", expect_warnings=["undefined-label"])
