import pytest

from sphinx_test_support.fixtures import check_diagnostics


def test_handles_locations_colors_and_continuations():
    check_diagnostics(
        "\033[31mfile.rst:7: ERROR: missing\n  detail\033[0m\nWARNING: deprecated",
        expect_errors=["missing\\s+detail"],
        expect_warnings=["deprecated"],
    )


@pytest.mark.parametrize(
    "output",
    [
        "",
        "ERROR: deprecated",
        "WARNING: deprecated\nWARNING: deprecated",
        "WARNING: deprecated\nx:1: ERROR: other",
        "WARNING: different",
    ],
)
def test_matches_once_with_correct_severity(output):
    with pytest.raises(AssertionError):
        check_diagnostics(output, expect_warnings=["deprecated"])
