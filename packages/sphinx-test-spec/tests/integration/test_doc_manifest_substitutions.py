import json

import pytest

from sphinx_test_spec.manifest import validate_manifest


@pytest.mark.parametrize("builder", ["html", "testspec"])
def test_manifest_contains_step_ids_and_resolved_substitutions(sphinx_build, builder):
    result = sphinx_build("manifest-substitutions", builder=builder)

    assert result.path("testspec-resources.json").is_file()
    manifest = result.read_json("testspec-manifest.json")
    validate_manifest(manifest)

    first, second = manifest["cases"]
    assert first["id"] == "CASE_100"
    assert first["title"] == "Verify CamelBrand"
    assert first["steps"][0]["action"] == "Start CamelBrand."
    assert first["steps"][0]["reaction"] == "CamelBrand shows the Ready state."
    assert first["steps"][0]["action_id"] == "ACTION_START"
    assert first["steps"][0]["reaction_id"] == "REACTION_STARTED"

    assert first["steps"][1]["action"] == "Stop CamelBrand."
    assert first["steps"][1]["reaction"] == "CamelBrand is stopped."
    assert "action_id" not in first["steps"][1]
    assert "reaction_id" not in first["steps"][1]

    assert second["id"] == "CASE_200"
    assert second["steps"][0]["action_id"] == "ACTION_START"
    assert second["steps"][0]["reaction_id"] == "REACTION_STARTED"
    assert second["steps"][1]["action_id"] == "ACTION_ONLY"
    assert "reaction_id" not in second["steps"][1]
    assert "action_id" not in second["steps"][2]
    assert second["steps"][2]["reaction_id"] == "REACTION_ONLY"
    assert "|branding_camel_name|" not in json.dumps(manifest)

    if result.app.builder.name == "html":
        html = result.html
        assert "Start CamelBrand." in html
        assert "CamelBrand shows the" in html
    else:
        assert not result.path("index.html").exists()
