import os

project = "sphinx-test-spec"
extensions = ["sphinx_test_spec"]
html_theme = "procitec"
copyright = "2026, PROCITEC GmbH"
exclude_patterns = ["_build"]
if os.environ.get("SPHINX_WORKSPACE_SITE"):
    html_theme_options = {"color_scheme": "auto", "extra_nav_links": {"All packages": "../index.html"}}
