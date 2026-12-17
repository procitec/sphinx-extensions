"""Register the PROCITEC HTML theme through Sphinx's theme entry point."""

from pathlib import Path

from docutils import nodes
from sphinx.errors import ConfigError
from sphinx.util.docutils import SphinxRole


class RedRole(SphinxRole):
    """Mark text for display in PROCITEC red without emitting raw HTML."""

    def run(self):
        return [nodes.inline(self.rawtext, self.text, classes=["procitec-red"])], []


def setup(app):
    options = app.config.html_theme_options
    if options.get("brand", "procitec") not in ("procitec", "go2signals"):
        raise ConfigError("The procitec theme requires brand 'procitec' or 'go2signals'.")
    if options.get("heading_style", "plain") not in ("plain", "underline"):
        raise ConfigError("The procitec theme requires heading_style 'plain' or 'underline'.")
    for key in ("red_headings", "underline_headings"):
        levels = options.get(key, [])
        if not isinstance(levels, (list, tuple)) or any(
            type(level) is not int or not 1 <= level <= 6 for level in levels
        ):
            raise ConfigError(f"{key} must be a list of heading levels from 1 to 6, e.g. [1, 2].")
    if options.get("table_striping", "marp") not in ("subtle", "marp", "off"):
        raise ConfigError("table_striping must be 'subtle', 'marp' or 'off'.")
    app.add_role("red", RedRole())
    app.add_html_theme("procitec", str(Path(__file__).parent / "theme"))
    return {"parallel_read_safe": True, "parallel_write_safe": True}
