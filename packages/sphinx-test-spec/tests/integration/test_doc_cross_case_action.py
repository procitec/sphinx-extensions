def test_action_reference_across_cases(sphinx_build):
    result = sphinx_build("cross-case-action")
    link = result.one('a.reference.internal[href="#test-action-1.ID_TEST_001"] code.test-action')
    assert link.get_text() == "1.0"
