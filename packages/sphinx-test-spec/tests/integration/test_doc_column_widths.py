def test_doc_column_widths(sphinx_build):
    result = sphinx_build("column-widths")
    html = result.html

    assert "<colgroup>" in html
    assert html.count('<col style="width: 10.0%" />') == 2
    assert html.count('<col style="width: 40.0%" />') == 2
