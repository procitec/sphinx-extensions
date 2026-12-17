import subprocess
import sys

import pytest


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
@pytest.mark.parametrize("brand", ["procitec", "go2signals"])
def test_theme(tmp_path, builder, brand):
    out = tmp_path / "_build"
    wide = brand == "go2signals"
    options = {"brand": brand, "show_search": not wide, "sticky_sidebar": not wide, "show_version": not wide}
    if wide:
        options.update(body_max_width=None, body_min_width=600, sidebarwidth=310, text_max_width=None)
    (tmp_path / "conf.py").write_text(
        f"project='Manual'\nrelease='2.1'\nhtml_theme='procitec'\nhtml_theme_options={options!r}\n", encoding="utf-8"
    )
    (tmp_path / "index.rst").write_text("Manual\n======\n\n.. toctree::\n\n   usage\n", encoding="utf-8")
    (tmp_path / "usage.rst").write_text("Usage\n=====\n\nExample.\n", encoding="utf-8")
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", "-b", builder, tmp_path, out], check=True)
    html = (out / "index.html").read_text(encoding="utf-8")
    static = out / "_static"
    logo = "go2signals.svg" if wide else "procitec-full.png"
    assert logo in html and (static / logo).is_file()
    assert "procitec.css" in html and "typography.css" in html
    assert len(list((static / "fonts").glob("*.woff2"))) == 4
    css = (static / "procitec.css").read_text(encoding="utf-8")
    assert ("--page: none;" if wide else "--page: 1120px;") in css
    assert ("--sidebar: 310px;" if wide else "--sidebar: 260px;") in css
    assert ("--text: none;" if wide else "--text: 74ch;") in css
    assert ("--minimum: 600px;" if wide else "--minimum: 0px;") in css
    assert ('name="q"' in html) == (builder == "html" and not wide)
    if builder == "html":
        assert (out / "search.html").exists() and (out / "searchindex.js").exists()
    assert ("position: sticky" in css) != wide
    assert (".sidebar-contents" in css) != wide
    assert 'class="sidebar-contents"' in html
    assert ('class="edition"' in html) != wide
    if builder == "html":
        assert 'class="chapters"' in html
        assert 'class="crumbs"' in (out / "usage.html").read_text(encoding="utf-8")


def test_no_sidebar(tmp_path):
    out = tmp_path / "_build"
    (tmp_path / "conf.py").write_text("html_theme='procitec'\nhtml_theme_options={'nosidebar': True}\n")
    (tmp_path / "index.rst").write_text("Manual\n======\n")
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", tmp_path, out], check=True)
    assert 'class="sphinxsidebar"' not in (out / "index.html").read_text(encoding="utf-8")
