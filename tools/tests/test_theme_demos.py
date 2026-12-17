import ast
import json
import runpy

import pytest
from theme_demos import SOURCE, previews


def test_unique_demo_directories():
    keys = [key for _, key, _, _ in previews()]
    assert len(keys) == len(set(keys))


@pytest.mark.parametrize(("group", "key", "label", "options"), list(previews()))
def test_demo_config(monkeypatch, group, key, label, options):
    demo = {"group": group, "key": key, "label": label, "options": options}
    monkeypatch.setenv("PROCITEC_THEME_DEMO", json.dumps(demo))
    config = runpy.run_path(str(SOURCE / "conf.py"))
    assert (SOURCE / f"{group}.inc").is_file()
    theme, settings = ast.parse(config["html_context"]["snippet"]).body
    assert theme.targets[0].id == "html_theme"
    assert ast.literal_eval(theme.value) == config["html_theme"]
    assert settings.targets[0].id == "html_theme_options"
    assert ast.literal_eval(settings.value) == config["html_theme_options"] == options
