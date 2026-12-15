def test_columns_header(sphinx_build):
    result = sphinx_build("columns-headers", expect_warnings=["use of headers option is deprecated"])
    html = result.html

    assert "Example for a simple table" in html

    assert [th.get_text(strip=True) for th in result.select("thead th.head")] == [
        "Auto ID",
        "First Column",
        "Second Column",
    ]

    assert "multiline column" in html
