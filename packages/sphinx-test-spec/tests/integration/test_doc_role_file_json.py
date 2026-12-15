def test_doc_role_file_json(sphinx_build):
    result = sphinx_build("role-file-json")
    html = result.html
    json_content = result.read_json("testspec-resources.json")
    assert not result.path("testspec.json").exists()

    assert html.count("signal.wav") == 2
    assert html.count("test1.wav") == 2
    assert html.count("test2.snd") == 2
    assert html.count('<li class="test-filelist-item">signal.wav</li>') == 1
    assert html.count('<li class="test-filelist-item">signals/test1.wav</li>') == 1
    assert html.count('<li class="test-filelist-item">/a/b/c/filein/test2.snd</li>') == 1

    assert len(json_content["files"].keys()) == 3
    assert json_content["document"] == "index"
    assert sorted(json_content["files"].keys()) == ["/a/b/c/filein/test2.snd", "signal.wav", "signals/test1.wav"]
    for f in json_content["files"]:
        assert "suffix" in json_content["files"][f]
        assert "path" in json_content["files"][f]
        assert "name" in json_content["files"][f]
