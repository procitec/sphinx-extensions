"""Preview controls belong to the documentation build only."""

import json
import os

demo = json.loads(os.environ["PROCITEC_THEME_DEMO"])
project = "Signal recorder"
release = "1.0"
copyright = "2026, PROCITEC GmbH"
html_title = f"{project} · {demo['label']}"
html_theme = "procitec"
html_theme_options = demo["options"]
html_show_sourcelink = False
html_use_index = False
html_static_path = ["_static"]
html_css_files = ["preview.css"]
templates_path = ["_templates"]
exclude_patterns = ["chapter.rst"] if demo["group"] != "layout" else []
snippet = 'html_theme = "procitec"\nhtml_theme_options = {'
if html_theme_options:
    snippet += "\n" + "".join(f'    "{name}": {value!r},\n' for name, value in html_theme_options.items())
snippet += "}"
html_context = {"preview": demo, "snippet": snippet}


def select_sample(app, docname, source):
    if docname == "index":
        source[0] = f".. include:: {demo['group']}.inc\n"


def setup(app):
    app.connect("source-read", select_sample)
