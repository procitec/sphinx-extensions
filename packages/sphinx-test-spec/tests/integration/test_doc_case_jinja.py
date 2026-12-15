def test_case_jinja(sphinx_build):
    result = sphinx_build("case-jinja")
    assert 'print(f"this is my code")' in result.one("pre").get_text()
