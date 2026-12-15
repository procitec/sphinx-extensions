from __future__ import annotations

from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path

import pytest
from docutils.parsers.rst.directives.images import Image


class HTMLTags(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: dict[str, list[dict[str, str | None]]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.setdefault(tag, []).append(dict(attrs))


@pytest.mark.parametrize(
    ("builder", "auto_height", "configured_margin", "expected_margin"),
    [
        ("html", True, None, "0"),
        ("html", False, 8, "8px"),
        ("singlehtml", True, "0 auto", "0 auto"),
    ],
)
def test_html_image_styles(
    sphinx_build,
    tmp_path: Path,
    builder: str,
    auto_height: bool,
    configured_margin: str | int | None,
    expected_margin: str,
) -> None:
    srcdir = tmp_path / "source"
    srcdir.mkdir()
    conf = r"""from sphinx.writers.html5 import HTML5Translator

extensions = ['sphinx_autoimage']

class ProjectHTMLTranslator(HTML5Translator):
    def starttag(self, node, tagname, suffix="\n", **attributes):
        if tagname == "img":
            attributes["data-project-translator"] = "active"
        return super().starttag(node, tagname, suffix, **attributes)

def setup(app):
    for builder in ("html", "singlehtml"):
        app.set_translator(builder, ProjectHTMLTranslator)
"""
    if not auto_height:
        conf += "autoimage_auto_height = False\n"
    if configured_margin is not None:
        conf += f"autoimage_figure_margin = {configured_margin!r}\n"
    (srcdir / "conf.py").write_text(conf, encoding="utf-8")
    svg_path = srcdir / "diagram.svg"
    svg_path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"/>',
        encoding="utf-8",
    )
    (srcdir / "diagram.png").write_bytes(
        b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf2cAAAAASUVORK5CYII=")
    )
    index = """Autoimage test
==============

.. autoimage:: diagram.png
   :alt: Scaled image
   :width: 200px
   :height: 100px
   :scale-for: html=50
   :class: custom-image

.. autofigure:: diagram.svg
   :alt: Scaled figure image
   :scale: 50
   :class: custom-figure-image
   :figclass: custom-figure
   :target: https://example.com/

   Figure caption.

   .. image:: diagram.svg
      :alt: Plain legend image
      :height: 100px

.. autofigure:: diagram.svg
   :alt: Figure with margin override
   :margin: 1rem auto 0 -2px
   :figwidth: 80%

   Figure with an explicit margin.

.. figure:: diagram.svg
   :alt: Plain figure
   :figclass: plain-figure

   Plain figure.

.. autoimage:: diagram.svg
   :alt: Unscaled image with dimensions
   :width: 200
   :height: 100

.. autoimage:: diagram.svg
   :alt: Builder without matching scale
   :scale-for: latex=50
"""
    if "loading" in Image.option_spec:
        index += f"""
.. autofigure:: {svg_path.as_uri()}
   :alt: Embedded SVG
   :loading: embed
   :width: 200
   :height: 100
   :scale: 50
   :margin: 12px
"""
    (srcdir / "index.rst").write_text(index, encoding="utf-8")

    result = sphinx_build(srcdir=srcdir, builder=builder)
    html = HTMLTags()
    html.feed(result.html)
    images = {tag["alt"]: tag for tag in html.tags["img"]}
    default_figure, overridden_figure, plain_figure, *other_figures = html.tags["figure"]
    figure_classes = (default_figure["class"] or "").split()
    assert {"sphinx-autoimage", "custom-figure"} <= set(figure_classes)
    assert _inline_declarations(default_figure)["margin"] == expected_margin
    assert _inline_declarations(overridden_figure) == {"width": "80%", "margin": "1rem auto 0 -2px"}
    assert "plain-figure" in (plain_figure["class"] or "").split()
    assert "margin" not in _inline_declarations(plain_figure)
    assert all("margin" not in _inline_declarations(image) for image in images.values())

    for alt, custom_class in [("Scaled image", "custom-image"), ("Scaled figure image", "custom-figure-image")]:
        image = images[alt]
        classes = (image["class"] or "").split()
        assert {"sphinx-autoimage", custom_class} <= set(classes)
        assert image["data-project-translator"] == "active"
        declarations = _inline_declarations(image)
        if alt == "Scaled image":
            assert "width" not in image
            assert float(declarations["width"].removesuffix("px")) == 100
        elif "width" in declarations:
            _assert_css_size(image, 100, 50, auto_height)
        else:
            assert image["width"] == "100"
            assert image["height"] == "50"
        if auto_height:
            assert declarations["height"] == "auto"
            if alt == "Scaled image":
                assert "height: 50px;" in (image.get("style") or "") or "height: 50.0px;" in (image.get("style") or "")
        else:
            height = declarations.get("height", image.get("height") or "")
            assert float(height.removesuffix("px")) == 50
        assert "max-width" not in declarations

    with_dimensions = images["Unscaled image with dimensions"]
    if "width" in _inline_declarations(with_dimensions):
        _assert_css_size(with_dimensions, 200, 100, auto_height)
    else:
        assert with_dimensions["width"] == "200"
        assert with_dimensions["height"] == "100"
    without_scale = images["Builder without matching scale"]
    assert "width" not in without_scale
    assert "height" not in without_scale
    for image in [with_dimensions, without_scale]:
        assert "sphinx-autoimage" in (image["class"] or "").split()
        if "width" not in _inline_declarations(image):
            assert _inline_declarations(image) == ({"height": "auto"} if auto_height else {})

    plain = images["Plain legend image"]
    assert "sphinx-autoimage" not in (plain.get("class") or "").split()
    height = _inline_declarations(plain).get("height", plain.get("height") or "")
    assert float(height.removesuffix("px")) == 100

    if "loading" in Image.option_spec:
        (embedded_figure,) = other_figures
        assert _inline_declarations(embedded_figure)["margin"] == "12px"
        svg = next(tag for tag in html.tags["svg"] if "sphinx-autoimage" in (tag.get("class") or "").split())
        if "width" in _inline_declarations(svg):
            _assert_css_size(svg, 100, 50, auto_height)
        else:
            assert svg["width"] == "100"
            assert svg["height"] == "50"
            assert _inline_declarations(svg) == ({"height": "auto"} if auto_height else {})

    assert all("sphinx-autoimage.css" not in (tag.get("href") or "") for tag in html.tags["link"])


def _inline_declarations(tag: dict[str, str | None]) -> dict[str, str]:
    return {
        key.strip(): value.strip()
        for declaration in (tag.get("style") or "").split(";")
        if declaration.strip()
        for key, value in [declaration.split(":", 1)]
    }


def _assert_css_size(tag: dict[str, str | None], width: int, height: int, auto_height: bool) -> None:
    # Docutils 0.21 uses CSS sizes even for unitless dimensions.
    declarations = _inline_declarations(tag)
    assert float(declarations["width"].removesuffix("px")) == width
    heights = [
        item.split(":", 1)[1].strip() for item in (tag["style"] or "").split(";") if item.strip().startswith("height:")
    ]
    assert float(heights[0].removesuffix("px")) == height
    assert heights[1:] == (["auto"] if auto_height else [])
