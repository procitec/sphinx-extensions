"""Register the PROCITEC HTML theme through Sphinx's theme entry point."""

from pathlib import Path

from sphinx.errors import ConfigError


def setup(app):
    brand = app.config.html_theme_options.get("brand", "procitec")
    if brand not in ("procitec", "go2signals"):
        raise ConfigError("The procitec theme requires brand 'procitec' or 'go2signals'.")
    app.add_html_theme("procitec", str(Path(__file__).parent / "theme"))
    return {"parallel_read_safe": True, "parallel_write_safe": True}
