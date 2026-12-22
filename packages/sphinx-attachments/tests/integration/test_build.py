import os
import shutil
import sqlite3
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from bs4 import BeautifulSoup


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def src(tmp_path):
    root = tmp_path / "docs"
    put(
        root / "conf.py",
        f"""project = 'Example'
extensions = ['sphinx_autoimage', 'sphinx_attachments']
attachments_sources = ['files', {str(tmp_path / "outside")!r}]
autoimage_sources = ['decoy']
""",
    )
    put(
        root / "index.rst",
        """Example
=======

.. toctree::

   sub/page
   other

.. attachment-list::
""",
    )
    put(
        root / "other.rst",
        """Notes
=====

.. attachment:: secret.txt
   :title: Internal notes
   :hidden:

:attachment:`data.xml`
""",
    )
    put(
        root / "sub/page.rst",
        """Samples
=======

:attachment:`First <data.xml>` and :attachment:`nested/data.xml`

.. attachment-code:: data.xml
   :lines: 2
   :linenos:
   :caption: Example listing

.. attachment-code:: Ä test.unknown

.. attachment-image:: diagram one.svg
   :width: 50%

.. attachment-figure:: diagram one.svg
   :scale-for: html=80
   :margin: 3px

   Diagram caption
""",
    )
    put(root / "sub/data.xml", "<root>\n<local/>\n</root>\n")
    put(root / "files/data.xml", "<shared/>")
    put(tmp_path / "outside/data.xml", "<ignored/>")
    put(tmp_path / "outside/nested/data.xml", "<nested/>")
    put(root / "files/secret.txt", "hidden")
    put(root / "files/unused.txt", "unused")
    put(tmp_path / "outside/Ä test.unknown", "Grüße <tag>")
    put(root / "files/diagram one.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"/>')
    put(root / "decoy/diagram one.svg", "wrong")
    return root


def build(src, builder="html", *, jobs=1, fails=False):
    out = src.parent / builder
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-W", "-b", builder, "-j", str(jobs), src, out],
        text=True,
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONFAULTHANDLER": "1"},
    )
    assert result.returncode >= 0, f"Sphinx terminated by signal {-result.returncode}\n{result.stdout}{result.stderr}"
    assert bool(result.returncode) == fails, result.stdout + result.stderr
    return result.stderr if fails else out


def page(path):
    return BeautifulSoup(path.read_bytes(), "html.parser", from_encoding="utf-8")


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
def test_offline(src, builder):
    out = build(src, builder)
    root = page(out / "index.html")
    links = root.select(".attachment-list a")
    assert len(links) == 5
    assert {unquote(a["href"]).split("/")[-1] for a in links} == {"data.xml", "Ä test.unknown", "secret.txt"}
    assert len(list((out / "_downloads").glob("*/*"))) == 5
    assert len(list((out / "_images").glob("*"))) == 1
    for html in out.rglob("*.html"):
        for a in page(html).select("a.download"):
            assert (html.parent / unquote(a["href"])).is_file()
    assert {(out / unquote(a["href"])).read_text(encoding="utf-8") for a in links} == {
        "<shared/>",
        "<nested/>",
        "<root>\n<local/>\n</root>\n",
        "hidden",
        "Grüße <tag>",
    }
    doc = page(out / "sub/page.html") if builder == "html" else root
    assert doc.select_one("div.highlight-xml pre").get_text().strip().endswith("<local/>")
    assert "Grüße <tag>" in doc.get_text()
    assert "First" in [a.get_text() for a in doc.select("a.download")]
    assert "<literal>" not in doc.get_text()
    assert "margin: 3px" in doc.select_one("figure")["style"]
    assert root.get_text().count("Internal notes") == 1
    assert next((out / "_images").iterdir()).read_bytes() == (src / "files/diagram one.svg").read_bytes()


def test_incremental(src):
    jobs = 1 if sys.platform == "win32" else 2
    out = build(src, jobs=jobs)
    assert "Internal notes" in page(out / "index.html").get_text()
    time.sleep(1.05)
    put(src / "other.rst", "Notes\n=====\n")
    put(src / "sub/data.xml", "<root>\n<updated/>\n</root>")
    build(src, jobs=jobs)
    assert "Internal notes" not in page(out / "index.html").get_text()
    assert len(page(out / "index.html").select(".attachment-list a")) == 3
    assert "<updated/>" in page(out / "sub/page.html").get_text()


@pytest.mark.parametrize("target", ["missing.xml", "https://example.org/a.txt", "diagram one.svg.missing"])
def test_missing(src, target):
    put(src / "other.rst", f"Notes\n=====\n\n.. attachment-code:: {target}\n")
    error = build(src, fails=True)
    assert "other.rst:4" in error and target in error


def test_encoding_and_fallback(src):
    (src / "files/latin.txt").write_bytes(b"Gr\xfc\xdfe")
    put(
        src / "other.rst",
        """Notes
=====

.. attachment-code:: latin.txt
   :encoding: latin-1
   :language: text

.. attachment:: secret.txt

   Details about the file.
""",
    )
    out = build(src, "text")
    text = (out / "other.txt").read_text(encoding="utf-8")
    assert "Grüße" in text and "Details about the file." in text


@pytest.fixture
def pdf_src(src):
    pytest.importorskip("sphinx_simplepdf")
    put(src / "_static/simplepdf-test.css", Path(__file__).with_name("simplepdf-test.css").read_text(encoding="utf-8"))
    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write("""
simplepdf_use_weasyprint_api = True
html_static_path = ["_static"]
html_css_files = ["simplepdf-test.css"]
""")
    return src


@pytest.mark.parametrize("embed,images", [(True, False), (True, True), (False, True)])
def test_pdf(pdf_src, embed, images):
    src = pdf_src
    from pypdf import PdfReader

    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write(f"""
extensions.append('sphinx_test_spec')
attachments_embed_pdf = {embed}
attachments_embed_images = {images}
""")
    out = build(src, "simplepdf")
    pdf = PdfReader(out / "Example.pdf")
    expected = [out / "testspec-manifest.json"]
    if embed:
        expected.extend(
            [
                src / "sub/data.xml",
                src / "files/data.xml",
                src.parent / "outside/nested/data.xml",
                src / "files/secret.txt",
                src.parent / "outside/Ä test.unknown",
            ]
        )
        if images:
            expected.append(src / "files/diagram one.svg")
    assert sorted((a.alternative_name or a.name, a.content) for a in pdf.attachment_list) == sorted(
        (p.name, p.read_bytes()) for p in expected
    )
    assert "local" in "".join(p.extract_text() for p in pdf.pages)
    html = page(out / "index.html")
    if not embed:
        assert not html.select("table.attachment-list, a.attachment-ref")
        assert not pdf_links(pdf)
        assert "First" in html.get_text() and "diagram one.svg" in html.get_text()
        assert "Internal notes" not in html.get_text()
        return
    number = 4 if images else 3
    assert f"First [Attachment {number}]" in " ".join(" ".join(p.extract_text() for p in pdf.pages).split())
    assert pdf_links(pdf).count(f"sphinx-attachment-{number}") == 2
    assert len(html.select("table.attachment-list tbody tr")) == (6 if images else 5)
    assert bool(html.select_one("figure + p a.attachment-ref")) == images


def pdf_links(pdf):
    return [
        annotation["/Dest"]
        for page in pdf.pages
        for ref in page.get("/Annots", [])
        if (annotation := ref.get_object()).get("/Subtype") == "/Link"
        and str(annotation.get("/Dest", "")).startswith("sphinx-attachment-")
    ]


@pytest.mark.parametrize("lists", [0, 1, 2])
def test_pdf_numbered_links(pdf_src, lists):
    src = pdf_src
    from pypdf import PdfReader

    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write("\nlanguage = 'de'\n")
    index = src / "index.rst"
    put(index, index.read_text(encoding="utf-8").replace(".. attachment-list::", ".. attachment-list::\n\n" * lists))
    with (src / "other.rst").open("a", encoding="utf-8") as doc:
        doc.write("\n.. attachment:: sample.txt\n   :title: Anleitung\n")
    put(src / "files/sample.txt", "Use the export button.")
    out = build(src, "simplepdf")
    html = page(out / "index.html")
    tables = html.select("table.attachment-list")
    assert len(tables) == lists
    pdf = PdfReader(out / "Example.pdf")
    assert len(list(pdf.attachment_list)) == 7
    assert "Anlagen" not in html.get_text()
    if not lists:
        assert not html.select("a.attachment-ref")
        assert not pdf_links(pdf)
        assert not any(name.startswith("sphinx-attachment-") for name in pdf.named_destinations)
        text = " ".join(" ".join(p.extract_text() for p in pdf.pages).split())
        assert "[Anlage" not in text and "Internal notes" not in text
        assert all(label in text for label in ("First", "Anleitung", "data.xml", "diagram one.svg"))
        return
    expected_rows = [
        ["A1", "Anleitung", "sample.txt"],
        ["A2", "—", "data.xml"],
        ["A3", "—", "data.xml"],
        ["A4", "—", "diagram one.svg"],
        ["A5", "First", "data.xml"],
        ["A6", "Internal notes", "secret.txt"],
        ["A7", "—", "Ä test.unknown"],
    ]
    for table in tables:
        assert [th.get_text(strip=True) for th in table.select("th")] == ["Nr.", "Bezeichnung", "Dateiname"]
        assert [
            [cell.get_text(strip=True) for cell in row.select("td")] for row in table.select("tbody tr")
        ] == expected_rows
    anchors = [f"sphinx-attachment-{n}" for n in range(1, 8)]
    assert [row["id"] for row in html.select("table.attachment-list tr[id]")] == anchors
    # The first and third mentions resolve to the same file. Hidden files
    # consume a number but never generate an inline marker.
    numbers = [5, 3, 5, 7, 4, 4, 2, 1]
    markers = html.select("a.attachment-ref")
    assert [a.get_text().replace("\u00a0", " ") for a in markers] == [f"[Anlage {n}]" for n in numbers]
    assert [a["href"] for a in markers] == ["#" + anchors[n - 1] for n in numbers]

    assert pdf_links(pdf) == [anchors[n - 1] for n in numbers]
    assert [a.content for a in pdf.attachment_list if a.name == "diagram one.svg"] == [
        (src / "files/diagram one.svg").read_bytes()
    ]
    assert "Diagram caption" in html.select_one("figure").get_text()
    assert html.select_one("figure + p a.attachment-ref")["href"] == "#sphinx-attachment-4"
    destinations = [pdf.named_destinations[anchor] for anchor in anchors]
    positions = [(pdf.get_destination_page_number(d), -float(d.top)) for d in destinations]
    assert positions == sorted(set(positions))
    for n, (page_number, _) in enumerate(positions, 1):
        assert f"A{n}" in pdf.pages[page_number].extract_text()
    text = " ".join(" ".join(p.extract_text() for p in pdf.pages).split())
    assert "First [Anlage 5]" in text
    assert "Anleitung [Anlage 1]" in text
    assert "data.xml [Anlage 5]" in text
    assert text.count("diagram one.svg [Anlage 4]") == 2


def test_pdf_image_with_target_and_download(pdf_src):
    src = pdf_src
    from pypdf import PdfReader

    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write("\nattachments_embed_images = False\n")
    put(
        src / "index.rst",
        """Example
=======

.. toctree::

   sub/page
   other

.. attachment-list::
""",
    )
    put(
        src / "sub/page.rst",
        """Preview
=======

.. attachment-image:: diagram one.svg
   :target: https://example.org/
""",
    )
    put(
        src / "other.rst",
        """Source
======

:attachment:`Original <diagram one.svg>`
""",
    )
    out = build(src, "simplepdf")
    html = page(out / "index.html")
    assert html.select_one('a[href="https://example.org/"] img')
    assert len(html.select("table.attachment-list tbody tr")) == 1
    pdf = PdfReader(out / "Example.pdf")
    assert pdf_links(pdf) == ["sphinx-attachment-1"] * 2
    assert [a.content for a in pdf.attachment_list] == [(src / "files/diagram one.svg").read_bytes()]


def qthelp_files(out):
    tree = ET.parse(next(out.glob("*.qhp")))
    return [node.text for node in tree.findall("./filterSection/files/file")]


@pytest.mark.parametrize(
    ("prefix", "base"),
    [
        (None, "qthelp://org.sphinx.example/doc/"),
        ("attachment://", "attachment://org.example.help/doc/"),
        ("app://viewer/open", "app://viewer/open/"),
    ],
)
def test_qthelp(src, prefix, base):
    directory = "_static/attachments"
    if prefix:
        directory = "_static/manual files"
        with (src / "conf.py").open("a", encoding="utf-8") as conf:
            conf.write(f"""
qthelp_namespace = "Org..Example.Help"
attachments_qthelp_dir = {directory!r}
attachments_qthelp_prefix = {prefix!r}
""")
    put(src / "files/reader.js", "// example source")
    with (src / "other.rst").open("a", encoding="utf-8") as doc:
        doc.write("\n.. attachment:: reader.js\n   :title: Source\n")
    out = build(src, "qthelp", jobs=1 if sys.platform == "win32" else 2)
    manifest = qthelp_files(out)
    assert not any(path.startswith("_downloads/") for path in manifest)
    files = [path for path in manifest if path.startswith(directory + "/")]
    assert len(files) == len(set(files)) == 7
    assert {(out / path).read_bytes() for path in files} == {
        path.read_bytes()
        for path in [
            src / "files/reader.js",
            src / "files/secret.txt",
            src / "files/diagram one.svg",
            src / "sub/data.xml",
            src / "files/data.xml",
            src.parent / "outside/nested/data.xml",
            src.parent / "outside/Ä test.unknown",
        ]
    }
    assert len(page(out / "index.html").select(".attachment-list a.attachment")) == 7
    assert len(page(out / "sub/page.html").select("a.attachment")) == 6
    assert len(page(out / "other.html").select("a.attachment")) == 2
    for html in out.rglob("*.html"):
        for link in page(html).select("a.attachment"):
            href = link["href"]
            assert href.startswith(base) and " " not in href
            assert unquote(href.removeprefix(base)) in files
    assert "reader.js" in page(out / "other.html").select("a.attachment")[-1]["href"]
    assert page(out / "sub/page.html").select_one("img.sphinx-autoimage")["src"].startswith("../_images/")


def test_qthelp_incremental(src):
    out = build(src, "qthelp")
    assert any(path.endswith("/secret.txt") for path in qthelp_files(out))
    time.sleep(1.05)
    put(src / "other.rst", "Notes\n=====\n")
    build(src, "qthelp")
    assert not any(path.endswith("/secret.txt") for path in qthelp_files(out))
    assert "Internal notes" not in page(out / "index.html").get_text()


@pytest.mark.parametrize(
    ("key", "value"), [("dir", "_static/../other"), ("prefix", "javascript://"), ("prefix", "wrong")]
)
def test_qthelp_invalid_config(src, key, value):
    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write(f"\nattachments_qthelp_{key} = {value!r}\n")
    assert f"attachments_qthelp_{key}" in build(src, "qthelp", fails=True)


def test_qthelp_compiled(src):
    generator = shutil.which("qhelpgenerator") or shutil.which("qhelpgenerator-qt5")
    if not generator:
        pytest.skip("Qt Help generator unavailable")
    put(src / "files/reader.js", "// example source")
    with (src / "other.rst").open("a", encoding="utf-8") as doc:
        doc.write("\n:attachment:`reader.js`\n")
    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write("\nattachments_qthelp_prefix = 'attachment://'\n")
    out = build(src, "qthelp")
    subprocess.run(
        [generator, next(out.glob("*.qhp")).name, "-o", "example.qch"],
        cwd=out,
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        check=True,
    )
    links = page(out / "index.html").select(".attachment-list a.attachment")
    assert len(links) == 7
    with sqlite3.connect(out / "example.qch") as db:
        names = {row[0] for row in db.execute("SELECT Name FROM FileNameTable")}
        for link in links:
            url = urlsplit(link["href"])
            assert url.scheme == "attachment" and url.netloc == "org.sphinx.example"
            assert unquote(url.path).removeprefix("/doc/") in names
