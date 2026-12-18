import os

project = "sphinx-procitec-theme"
html_theme = "procitec"
copyright = "2026, PROCITEC GmbH"
exclude_patterns = ["_build"]
if os.environ.get("SPHINX_WORKSPACE_SITE"):
    tags.add("workspace_site")  # noqa: F821
    html_theme_options = {"color_scheme": "auto", "extra_nav_links": {"All packages": "../index.html"}}
