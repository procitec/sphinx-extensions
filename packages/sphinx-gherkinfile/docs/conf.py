import os
from pathlib import Path

project = "sphinx-gherkinfile"
extensions = ["sphinx_gherkinfile"]
html_theme = "alabaster"
exclude_patterns = ["_build"]
if os.environ.get("SPHINX_WORKSPACE_SITE"):
    html_theme_options = {"extra_nav_links": {"All packages": "../index.html"}}

shared_static = Path(__file__).resolve().parents[3] / "docs" / "_static"
if shared_static.is_dir():
    html_static_path = [str(shared_static)]
    html_css_files = ["typography.css"]
