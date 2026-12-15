def test_role_references(sphinx_build):
    result = sphinx_build("role-references")
    html = result.html

    assert "Example for a simple table" in html

    for target in ("row-ROW_1", "row-ROW_2", "table-This is a table title"):
        assert result.one(f'[id="{target}"]')
        assert result.select(f'a[href="#{target}"]')
    assert result.one("#row-ROW_1 td.tbl-col:first-child p").text.startswith("This is a colum")
