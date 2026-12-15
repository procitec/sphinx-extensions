def test_doc_no_reactions(sphinx_build):
    result = sphinx_build("no-reactions")
    html = result.html

    assert "The calculator sums and shows you ‘4’ as result." not in html
    assert "The calculator does show ‘0’ or shows nothing" not in html

    assert len(result.select("tr")) == 3
    assert len(result.select("table")) == 1
