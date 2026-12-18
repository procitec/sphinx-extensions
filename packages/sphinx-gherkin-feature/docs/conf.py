import os

project = "sphinx-gherkin-feature"
extensions = ["sphinx_gherkin_feature"]
html_theme = "procitec"
copyright = "2026, PROCITEC GmbH"
exclude_patterns = ["_build"]
gherkin_feature_lint = True
gherkin_feature_write_file = True
if os.environ.get("SPHINX_WORKSPACE_SITE"):
    html_theme_options = {"color_scheme": "auto", "extra_nav_links": {"All packages": "../index.html"}}
