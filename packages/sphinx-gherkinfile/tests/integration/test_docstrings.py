def test_gherkinfile_directive_renders_docstrings_with_and_without_media_type(sphinx_build):
    result = sphinx_build("docstrings")

    text = result.text

    assert "Feature" in text
    assert "Doc strings are rendered" in text
    assert "Scenario" in text
    assert "Doc string without media type" in text
    assert "doc string without media type" in text
    assert "plain doc string content" in text
    assert "Doc string with media type" in text
    assert "doc string with media type" in text
    assert "typed doc string content" in text
