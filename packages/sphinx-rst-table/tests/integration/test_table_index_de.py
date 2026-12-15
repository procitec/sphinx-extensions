def test_doc_example(sphinx_build):
    result = sphinx_build("table-index-de")
    html = result.html

    assert "Einfache Tabelle" in html

    assert "mehrzeilige Zelle" in html

    assert "1.1" in html  # from autonumber config value

    assert 'title="Stichwortverzeichnis"' in html  # to ensure german is set as language

    assert "tbl-tbl.html" in html

    assert "Tabellen Index" in html

    html = result.path("tbl-tbl.html").read_text(encoding="utf-8")

    assert 'title="Tabellen Index"' in html
