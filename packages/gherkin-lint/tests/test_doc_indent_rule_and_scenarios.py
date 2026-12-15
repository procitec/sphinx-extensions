import pytest


@pytest.mark.parametrize(
    "test_linter",
    [{"srcdir": "doc_test/doc_indent_rule_and_scenarios"}],
    indirect=True,
)
def test_doc(test_linter):
    linter = test_linter
    assert len(linter.log) > 0
    assert linter.files == 1
    assert linter.errors == 3
    warnings = [r for r in linter.caplog if r.levelname == "WARNING"]
    assert len(warnings) == 3
