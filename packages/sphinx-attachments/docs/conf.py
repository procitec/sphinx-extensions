import os

project = "sphinx-attachments"
extensions = ["sphinx_attachments", "sphinx.ext.imgconverter"]
latex_elements = {"fontpkg": r"\usepackage{lmodern}"}
html_theme = "procitec"
copyright = "2026, PROCITEC GmbH"
exclude_patterns = ["_build"]
if os.environ.get("SPHINX_WORKSPACE_SITE"):
    html_theme_options = {"color_scheme": "auto", "extra_nav_links": {"All packages": "../index.html"}}
attachments_sources = ["files"]
