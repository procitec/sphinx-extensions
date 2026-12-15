def test_columns_colspan(sphinx_build):
    result = sphinx_build("columns-colspan", expect_warnings=["use of headers option is deprecated"])
    html = result.html

    assert "Example for a colspan table" in html

    assert [th.get_text(strip=True) for th in result.select("thead th.head")] == [
        "Auto ID",
        "First Column",
        "Second Column",
    ]

    cell = result.one('td[colspan="2"]')
    assert cell.get_text(strip=True) == "This should be spanned"
    assert cell.find_next_sibling("td") is None
    assert [td.get_text(strip=True) for td in result.select("tbody tr:last-child td.tbl-col")][-2:] == ["r3c1", "r3c2"]
