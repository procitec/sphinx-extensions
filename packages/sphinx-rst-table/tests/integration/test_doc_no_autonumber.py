def test_doc_no_autonumber(sphinx_build):
    result = sphinx_build("no-autonumber")
    html = result.html

    assert "Example for a simple table" in html

    assert "multiline column" in html

    assert ">1.1</td>" not in html  # from autonumber config value
