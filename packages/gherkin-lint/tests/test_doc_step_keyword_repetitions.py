import pytest


@pytest.mark.parametrize(
    "test_linter",
    [{"srcdir": "doc_test/doc_keyword_repetition"}],
    indirect=True,
)
def test_doc(test_linter):
    linter = test_linter
    assert len(linter.log) > 0
    assert linter.errors == 7
    assert linter.files == 2
    warnings = [r for r in linter.caplog if r.levelname == "WARNING"]
    assert len(warnings) == 7
