from types import SimpleNamespace

import pytest

from sphinx_rst_table.domain import TblDomain


@pytest.mark.parametrize("kind", ["rows", "tables"])
def test_domain_merges_only_assigned_documents_and_removes_stale_entries(kind):
    domain = TblDomain(SimpleNamespace(domaindata={}))
    first = ("a", "a", "Table", "index", "a", 0)
    second = ("b", "b", "Table", "other", "b", 0)
    domain.data[kind].append(first)
    worker = {"tables": [], "rows": [], kind: [first, second]}
    domain.merge_domaindata({"other"}, worker)
    assert list(domain.get_objects()) == [first, second]
    domain.clear_doc("index")
    assert list(domain.get_objects()) == [second]
