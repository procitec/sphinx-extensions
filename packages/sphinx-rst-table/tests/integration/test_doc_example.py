def test_doc_example(sphinx_build):
    result = sphinx_build("example")
    html = result.html

    assert "Example for a simple table" in html

    assert "multiline column" in html

    assert "1.1" in html  # from autonumber config value
