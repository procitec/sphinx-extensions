def test_doc_role_case(sphinx_build):
    result = sphinx_build("role-case")
    html = result.html

    assert (
        'As you can read in <a class="reference internal" href="#test-case-Summarize and Clear values in calculator"'
        in html
    )
