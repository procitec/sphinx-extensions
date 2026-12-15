def test_role_references(sphinx_build):
    result = sphinx_build("role-references-autonumber")
    html = result.html

    assert "Example for a simple table" in html

    for target in ("row-ROW_1", "row-ROW_2", "table-This is a table title"):
        assert result.one(f'[id="{target}"]')
        assert result.select(f'a[href="#{target}"]')
    for row in (1, 2):
        assert result.one(f"#row-ROW_{row} td.tbl-col:first-child").get_text(strip=True) == f"1.{row}"
