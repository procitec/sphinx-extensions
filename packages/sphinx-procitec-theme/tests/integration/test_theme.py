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
    assert ("max-width: none;" if wide else "max-width: 1120px;") in css
    assert ("flex: 0 0 310px;" if wide else "flex: 0 0 260px;") in css
    assert ("max-width: none;" if wide else "max-width: 74ch;") in css
    assert ("div.documentwrapper { min-width: 600px;" if wide else "div.documentwrapper { min-width: 0px;") in css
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


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
@pytest.mark.parametrize("style", [None, "plain", "underline", "invalid"])
@pytest.mark.parametrize("uppercase", [False, True])
def test_heading_style(tmp_path, builder, style, uppercase):
    out = tmp_path / "_build"
    options = {} if style is None else {"heading_style": style}
    if uppercase or style is not None:
        options["uppercase_headings"] = uppercase
    (tmp_path / "conf.py").write_text(f"html_theme = 'procitec'\nhtml_theme_options = {options!r}\n", encoding="utf-8")
    (tmp_path / "index.rst").write_text("Manual\n======\n\nSetup\n-----\n\nOptions\n~~~~~~~\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-qW", "-b", builder, tmp_path, out],
        capture_output=True,
        text=True,
        check=False,
    )
    if style == "invalid":
        assert result.returncode and "heading_style" in result.stderr
        return
    assert result.returncode == 0, result.stderr
    css = (out / "_static/procitec-light.css").read_text(encoding="utf-8")
    assert ("border-bottom: 2px solid #e40046" in css) == (style == "underline")
    assert ("border-bottom: 1px solid #d7dadd" in css) == (style == "underline")
    css = (out / "_static/procitec.css").read_text(encoding="utf-8")
    assert ("div.body h1, div.body h2, div.body h3 { text-transform: uppercase;" in css) == uppercase
    assert "Setup" in (out / "index.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
@pytest.mark.parametrize(
    ("options", "levels", "shade"),
    [
        ({}, [1], "#f5f6f7"),
        ({"red_headings": [2, 4, 6], "table_striping": "subtle", "red_list_markers": True}, [2, 4, 6], "#fbfbfc"),
        ({"red_headings": [], "table_striping": "off", "red_list_markers": False}, [], None),
    ],
)
def test_colors(tmp_path, builder, options, levels, shade):
    out = tmp_path / "_build"
    (tmp_path / "conf.py").write_text(f"html_theme = 'procitec'\nhtml_theme_options = {options!r}\n", encoding="utf-8")
    (tmp_path / "index.rst").write_text(
        "Colors\n======\n\nColor :red:`A & B`.\n\n* :red:`List`\n\n.. list-table::\n\n   * - :red:`Cell`\n   * - Second\n",
        encoding="utf-8",
    )
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", "-b", builder, tmp_path, out], check=True)
    html = (out / "index.html").read_text(encoding="utf-8")
    css = (out / "_static/procitec-light.css").read_text(encoding="utf-8")
    for value in ("A &amp; B", "List", "Cell"):
        assert f'<span class="procitec-red">{value}</span>' in html
    assert "div.body .procitec-red { color: #e50045; }" in css
    assert ("div.body ul > li::marker, div.body ol > li::marker { color: #e50045; }" in css) == options.get(
        "red_list_markers", False
    )
    for level in range(1, 7):
        assert (f"div.body h{level} {{ color: #e50045; }}" in css) == (level in levels)
    if shade:
        assert f"background-color: {shade};" in css
    else:
        assert "tr:nth-child(even)" not in css


@pytest.mark.parametrize(
    "key,value",
    [
        ("color_scheme", "sepia"),
        ("underline_headings", [0]),
        ("underline_headings", [True]),
        ("underline_headings", "1,2"),
        ("underline_headings", [7]),
        ("red_headings", [0]),
        ("red_headings", [True]),
        ("red_headings", "1,2"),
        ("red_headings", [7]),
        ("table_striping", "dark"),
    ],
)
def test_invalid_colors(tmp_path, key, value):
    (tmp_path / "conf.py").write_text(f"html_theme='procitec'\nhtml_theme_options={{'{key}': {value!r}}}\n")
    (tmp_path / "index.rst").write_text("Colors\n======\n")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-qW", tmp_path, tmp_path / "_build"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode and key in result.stderr


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
@pytest.mark.parametrize("levels, style", [([1, 2, 3], None), ([], "underline"), ([1, 4, 5, 6], "plain")])
def test_underline_levels(tmp_path, builder, levels, style):
    out = tmp_path / "_build"
    options = {"underline_headings": levels, "red_headings": [3]}
    if style:
        options["heading_style"] = style
    (tmp_path / "conf.py").write_text(f"html_theme='procitec'\nhtml_theme_options={options!r}\n", encoding="utf-8")
    (tmp_path / "index.rst").write_text("Manual\n======\n", encoding="utf-8")
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", "-b", builder, tmp_path, out], check=True)
    css = (out / "_static/procitec-light.css").read_text(encoding="utf-8")
    for level in range(1, 7):
        line = "7px; border-bottom: 2px solid #e40046" if level <= 2 else "5px; border-bottom: 1px solid #d7dadd"
        assert (f"div.body h{level} {{ padding-bottom: {line}; }}" in css) == (level in levels)
        assert (f"div.body h{level} {{ color: #e50045; }}" in css) == (level == 3)


@pytest.mark.parametrize("builder", ["html", "singlehtml"])
@pytest.mark.parametrize("scheme", [None, "light", "auto", "dark"])
def test_color_scheme(tmp_path, builder, scheme):
    out = tmp_path / "_build"
    options = {"color_scheme": scheme} if scheme else {}
    (tmp_path / "conf.py").write_text(f"html_theme='procitec'\nhtml_theme_options={options!r}\n")
    (tmp_path / "index.rst").write_text("Manual\n======\n")
    subprocess.run([sys.executable, "-m", "sphinx", "-qW", "-b", builder, tmp_path, out], check=True)
    html = (out / "index.html").read_text(encoding="utf-8")
    assert html.index("procitec.css") < html.index("procitec-light.css")
    if scheme in ("dark", "auto"):
        assert html.index("procitec-light.css") < html.index("procitec-dark.css")
        media = "screen" if scheme == "dark" else "screen and (prefers-color-scheme: dark)"
        assert f'media="{media}"' in html
    else:
        assert "procitec-dark.css" not in html
    for name, shade in [("light", "#ffffff"), ("dark", "#191d23")]:
        css = (out / f"_static/procitec-{name}.css").read_text(encoding="utf-8")
        assert "var(" not in css and "@media" not in css and "@import" not in css
        assert f"background-color: {shade}" in css
    assert "div.body .highlight .k " in css
