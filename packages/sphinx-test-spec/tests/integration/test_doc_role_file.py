def test_doc_role_file(sphinx_build):
    result = sphinx_build("role-file")
    html = result.html

    assert html.count("example.zvd") == 2
    assert html.count("example.wav") == 2
    assert html.count('<li class="test-filelist-item">example.zvd</li>') == 1
    assert html.count('<li class="test-filelist-item">example.wav</li>') == 1
