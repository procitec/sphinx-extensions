def test_columns_header_rows(sphinx_build):
    result = sphinx_build("columns-header-rows")
    html = result.html

    assert "Example for a simple table" in html

    assert [th.get_text(strip=True) for th in result.select("thead th.head")] == [
        "Auto ID",
        "First Column",
        "Second Column",
    ]

    assert result.one("td.tbl-col p em").text == "italic"
    assert "This is a colum with italic content" in result.text

    assert "multiline column" in html
