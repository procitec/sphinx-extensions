def test_doc_options_class(sphinx_build):
    result = sphinx_build("options-class")
    assert len(result.select("table.table-class tr.row-class td.col-class")) == 2
