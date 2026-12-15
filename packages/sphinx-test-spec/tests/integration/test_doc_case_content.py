def test_case_content(sphinx_build):
    result = sphinx_build("case-content")
    html = result.html

    assert len(result.select("tr")) == 3
    assert len(result.select("table")) == 1

    assert "This is free text before the table after the title" in html
    assert "<tbody>\n<p>This is free text before the table after the title</p>" not in html
