"""Build separate manuals and compile the staged TeX without source access."""

import base64
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


def project(tmp_path, engine="pdflatex", *, embed=True, images=True):
    src = tmp_path / "src"
    src.mkdir()
    out = tmp_path / "latex"
    assets = tmp_path / "assets"
    assets.mkdir()
    (src / "conf.py").write_text(
        f"""
project = "Manuals"
extensions = ["sphinx_attachments"]
language = "de"
attachments_sources = ["../assets"]
attachments_embed_pdf = {embed}
attachments_embed_images = {images}
latex_engine = {engine!r}
latex_documents = [
    ("index", "manual.tex", "Handbuch", "Test", "manual"),
    ("second", "second.tex", "Zweites Buch", "Test", "manual"),
]

latex_elements = {{"fontpkg": r"\\usepackage{{lmodern}}"}}
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        """Handbuch
========

.. toctree::

   chapter

Anlagen
-------

.. attachment-list::
""",
        encoding="utf-8",
    )
    (src / "chapter.rst").write_text(
        """Kapitel
=======

:attachment:`Daten <data.xml>`

.. attachment-code:: data.xml
   :lines: 2

.. attachment:: other/data.xml
   :hidden:
   :title: Archiv

.. attachment:: Größe_50% & mehr.txt
   :title: Größe & Wert

.. attachment-image:: pixel.png
   :width: 20px

.. attachment-figure:: pixel.png

   Beispielbild
""",
        encoding="utf-8",
    )
    (src / "second.rst").write_text(
        """:orphan:

Weitere Anlagen
===============

:attachment:`second.txt`
""",
        encoding="utf-8",
    )
    data = {
        "data.xml": b"<root>\n<local/>\n</root>",
        "other/data.xml": b"hidden",
        "Größe_50% & mehr.txt": b"\x00\xff",
        "pixel.png": PNG,
        "second.txt": b"other manual",
    }
    for name, value in data.items():
        path = assets / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(value)
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", "-b", "latex", src, out], check=True)
    shutil.rmtree(src)
    shutil.rmtree(assets)
    return out, data


@pytest.mark.parametrize(("embed", "images", "count"), [(True, True, 4), (True, False, 3), (False, True, 0)])
def test_latex_project(tmp_path, embed, images, count):
    out, _ = project(tmp_path, embed=embed, images=images)
    tex = (out / "manual.tex").read_text(encoding="utf-8")
    second = (out / "second.tex").read_text(encoding="utf-8")
    assert tex.count(r"\embedfile[") == count
    assert tex.count(r"\hypertarget{sphinx-attachment-") == count
    assert tex.count(r"\hyperlink{sphinx-attachment-") == (count + int(embed and images))
    assert "second.txt" not in tex and "data.xml" not in second
    assert second.count(r"\embedfile[") == int(embed)
    assert "second.txt" in second and "Anlage~" not in second
    assert "sphinx-attachment-" not in second
    if not embed:
        assert "Dateiname" not in tex and "Anlage~" not in tex
        assert "Daten" in tex and "pixel.png" in tex
    assert len(list((out / "sphinx-attachments").glob("*.bin"))) == count + int(embed)
    assert (r"\usepackage{embedfile}" in tex) == embed


@pytest.mark.parametrize("engine", ["pdflatex", "lualatex"])
def test_latex_compiled(tmp_path, engine):
    for tool in (engine, "kpsewhich"):
        if not shutil.which(tool):
            pytest.skip(f"{tool} is not installed")
    packages = ["embedfile.sty", "ngerman.ldf", "fncychap.sty", "lmodern.sty"]
    if engine == "lualatex":
        packages.append("luaotfload-main.lua")
    for package in packages:
        if subprocess.run(["kpsewhich", package], capture_output=True).returncode:
            pytest.skip(f"Missing TeX package: {package}")
    from pypdf import PdfReader

    out, data = project(tmp_path, engine)
    for name in ("manual", "second"):
        for _ in range(2):
            run = subprocess.run(
                [engine, "-halt-on-error", "-interaction=nonstopmode", name + ".tex"], cwd=out, capture_output=True
            )
            assert run.returncode == 0, run.stdout.decode(errors="replace")[-2000:]
        pdf = PdfReader(out / (name + ".pdf"))
        expected = [(Path(k).name, v) for k, v in data.items() if (k == "second.txt") == (name == "second")]
        assert sorted((a.alternative_name or a.name, a.content) for a in pdf.attachment_list) == sorted(expected)
        links = [
            ref.get_object()["/A"]["/D"]
            for page in pdf.pages
            for ref in page.get("/Annots", [])
            if str(ref.get_object().get("/A", {}).get("/D", "")).startswith("sphinx-attachment-")
        ]
        assert sorted(links) == ([] if name == "second" else [f"sphinx-attachment-{n}" for n in (2, 2, 3, 4, 4)])
        destinations = pdf.named_destinations
        assert all(link in destinations for link in links)
        if name == "second":
            assert not any(key.startswith("sphinx-attachment-") for key in destinations)
            continue
        anchors = [destinations[f"sphinx-attachment-{n}"] for n in range(1, len(expected) + 1)]
        positions = [(pdf.get_destination_page_number(anchor), -float(anchor.top)) for anchor in anchors]
        assert positions == sorted(set(positions))
