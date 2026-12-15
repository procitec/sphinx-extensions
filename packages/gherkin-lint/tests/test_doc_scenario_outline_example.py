import pytest


@pytest.mark.parametrize(
    "test_linter",
    [{"srcdir": "doc_test/doc_scenario_outline_example"}],
    indirect=True,
)
def test_doc(test_linter):
    linter = test_linter
    assert len(linter.log) > 0
    assert linter.errors == 3
    assert linter.files == 4
    warnings = [r for r in linter.caplog if r.levelname == "WARNING"]
    assert len(warnings) == 3
