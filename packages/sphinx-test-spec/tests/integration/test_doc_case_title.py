def test_case_title(sphinx_build):
    result = sphinx_build("case-title")
    html = result.html

    assert len(result.select("tr")) == 4
    assert len(result.select("table")) == 2

    assert 'See if this code <code class="code' in html
    assert '<span class="pre">calculator</span></code>' in html
    assert "See if this section <" in html
