def test_doc_short_example(sphinx_build):
    result = sphinx_build("short-example")
    html = result.html

    assert "Example for a simple table" in html

    assert "This is also shown" in html
