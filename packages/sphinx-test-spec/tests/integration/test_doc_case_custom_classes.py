def test_case_classes(sphinx_build):
    result = sphinx_build("case-custom-classes")
    table = result.one("section.test-case-section table.test-case")
    assert len(result.select("table")) == 1
    assert len(table.select("tr")) == 3
    assert len(table.select("thead.test-case-head")) == 1
    assert len(table.select("tr.test-action")) == 2
    for role in ("action", "reaction", "action-state"):
        assert len(table.select(f"td.test-{role}")) == 2
    content = result.one("div.test-case-content.docutils.container > p")
    assert content.text == "This is free text before the table after the title"
    assert "custom-case" in table["class"]
    for role in ("action", "reaction"):
        assert len(table.select(f"td.test-{role}.custom-{role}")) == 1
