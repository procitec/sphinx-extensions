def test_doc_wrong_levels_reactions(sphinx_build):
    result = sphinx_build("wrong-level-reactions", expect_diagnostics=["already defined in a test::action"])
    html = result.html

    assert "The calculator sums and shows you ‘4’ as result." not in html
    assert "The calculator does show ‘0’ or shows nothing" not in html

    assert len(result.select("tr")) == 1
    assert len(result.select("table")) == 1
