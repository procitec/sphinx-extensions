from importlib.metadata import version

import pytest
from sphinx.util.parallel import parallel_available


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
def test_extensions_together(sphinx_build, builder):
    result = sphinx_build("all", builder=builder)
    for module in result.app.config.extensions:
        if module.startswith("sphinx_"):
            assert result.app.extensions[module].version == version(module.replace("_", "-"))
    assert "3px" in result.one("figure.sphinx-autoimage")["style"]
    assert result.one('figure img[alt="Status badge"]')
    assert "Release check" in result.text
    assert result.one('a.reference.internal[href*="CHECK"]')
    assert "External feature" in result.text
    assert "Successful login" in result.read_text("features/login.feature")
    assert result.read_json("testspec-manifest.json")["cases"][0]["id"] == "DEPLOY"


@pytest.mark.skipif(not parallel_available, reason="Sphinx parallel builds unavailable")
def test_parallel_read_and_merge(sphinx_project):
    project = sphinx_project("all", parallel=2)
    pages = [f"page{i}" for i in range(6)]
    for page in pages:
        project.write_file(
            page + ".rst",
            f"{page}\n=====\n\nSee :tbl:row:`CHECK`.\n\n.. test:case:: Check {page}\n   :id: CASE_{page}\n\n   .. test:action:: Start.\n\n      .. test:reaction:: Ready.\n",
        )
    index = project.srcdir / "index.rst"
    project.write_file(
        index.name, index.read_text(encoding="utf-8") + "\n.. toctree::\n\n" + "".join(f"   {p}\n" for p in pages)
    )
    result = project.build()
    assert result.app.parallel == 2
    assert result.one('a[href="index.html#row-CHECK"]', "page5.html")
    assert {case["id"] for case in result.read_json("testspec-manifest.json")["cases"]} == {
        "DEPLOY",
        *(f"CASE_{page}" for page in pages),
    }
