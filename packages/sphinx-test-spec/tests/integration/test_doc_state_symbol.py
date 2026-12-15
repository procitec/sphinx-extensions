def test_doc_state_symbol(sphinx_build):
    result = sphinx_build("state-symbol")
    html = result.html

    assert len(result.select("tr")) == 3
    assert len(result.select("table")) == 1

    assert "☐" in html
    assert html.count('<td class="test-action-state">☐</td>') == 2
