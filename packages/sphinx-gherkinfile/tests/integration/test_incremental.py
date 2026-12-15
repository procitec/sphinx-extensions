import os


def test_external_feature_triggers_rebuild(sphinx_project):
    project = sphinx_project("autofeature")
    first = project.build()
    assert "Parameter module changed" in first.text
    feature = project.srcdir / "parameter_module_changed.feature"
    assert any(str(path).endswith(feature.name) for path in first.app.env.dependencies["index"])
    project.write_file(
        feature.name, feature.read_text(encoding="utf-8").replace("Parameter module changed", "Updated module")
    )
    # Advance only this dependency, even on coarse filesystems.
    stamp = feature.stat().st_mtime + 2
    os.utime(feature, (stamp, stamp))
    second = project.build()
    assert "Updated module" in second.text
    assert "Parameter module changed" not in second.text
