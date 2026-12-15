def test_doc_role_action(sphinx_build):
    result = sphinx_build("role-action")
    for number in (1, 2):
        link = result.one(f'a.reference.internal[href="#test-action-1.ID_TEST_00{number}"] code.test-action')
        assert link.get_text() == f"1.{number - 1}"
    assert len(result.select("table.docutils tbody tr")) >= 6
    assert result.select('a[href="index.html#test-action-1.ID_TEST_001"]', "test-test.html")
    assert result.select('a[href^="index.html#test-case-Summarize"]', "test-test.html")
