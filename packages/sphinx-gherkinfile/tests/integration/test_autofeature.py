from __future__ import annotations

import re
from pathlib import Path

import pytest
from sphinx.errors import ExtensionError


def test_gherkinfile_directive_renders_feature_file(sphinx_build):
    result = sphinx_build("autofeature")
    html = result.html
    text = result.text

    assert "Feature" in text
    assert "Parameter module changed" in text
    assert "Scenario" in text
    assert "Changing a known parameter" in text
    assert "Given" in text
    assert "a module parameter file" in text
    assert "module_name" in text
    assert "RX" in text
    assert "The documentation includes a feature file that already exists on disk" in text
    assert re.search(r"<table", html)


def test_tags_are_rendered_inline_and_as_css_classes(sphinx_build):
    result = sphinx_build("autofeature")
    html = result.html
    assert "wip" in html

    assert '<p class="gherkin-tags">' not in html
    assert '<span class="gherkin-tags">' in html
    assert 'class="gherkin gherkin-feature feature tag_requirements"' in html
    assert 'class="gherkin gherkin-scenario scenario tag_wip"' in html
    assert 'class="gherkin-tag tag_wip"' in html
    assert re.search(r"Scenario.*Changing.*parameter.*gherkin-tag tag_wip", html, re.DOTALL)


def test_extension_uses_plain_directive_without_gherkin_domain(sphinx_build):
    result = sphinx_build("autofeature")

    with pytest.raises(ExtensionError):
        result.app.env.get_domain("gherkin")


def test_feature_file_is_registered_as_dependency(sphinx_build):
    result = sphinx_build("autofeature")
    dependencies = {Path(path) for path in result.app.env.dependencies["index"]}

    assert any(path.name == "parameter_module_changed.feature" for path in dependencies)


def test_gherkinfile_dirs_are_used_as_search_paths(sphinx_build):
    result = sphinx_build("search-paths")
    text = result.text

    dependencies = {Path(path) for path in result.app.env.dependencies["index"]}

    assert "Parameter module changed" in text
    assert any(
        path.name == "parameter_module_changed.feature" and path.parent.name == "features" for path in dependencies
    )
