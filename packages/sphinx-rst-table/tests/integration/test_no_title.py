def test_no_title(sphinx_build):
    result = sphinx_build("no-title", expect_diagnostics=[r"1 argument\(s\) required, 0 supplied"])
    html = result.html

    assert "Example for a simple table" in html

    assert "multiline column" not in html
