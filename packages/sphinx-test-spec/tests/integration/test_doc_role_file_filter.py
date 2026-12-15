def test_doc_role_file_filter(sphinx_build):
    result = sphinx_build("role-file-filter")
    html = result.html

    assert html.count("example.wav") == 1
    assert html.count("example.zvd") == 2

    assert html.count('<li class="test-filelist-item">example.zvd</li>') == 1
    assert html.count('<li class="test-filelist-item">example.wav</li>') == 0
