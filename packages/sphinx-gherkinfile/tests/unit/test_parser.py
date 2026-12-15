from __future__ import annotations

from sphinx_gherkinfile.gherkin import DefinitionBuildah, Step


def parse_first_step(raw_code: str) -> Step:
    document = DefinitionBuildah("docstrings.feature", raw_code).parse()
    return document.find_first(Step)


def test_docstring_without_media_type_can_be_parsed():
    step = parse_first_step(
        "Feature: Doc strings\n"
        "  Scenario: Without media type\n"
        "    Given a doc string without media type\n"
        '      """\n'
        "      plain doc string content\n"
        '      """\n'
    )

    assert step.docstring is not None
    assert step.docstring.content.strip() == "plain doc string content"
    assert step.docstring.mediatype in ("", None)
    assert step.docstring.delimiter == '"""'


def test_docstring_with_media_type_can_be_parsed():
    step = parse_first_step(
        "Feature: Doc strings\n"
        "  Scenario: With media type\n"
        "    Given a doc string with media type\n"
        '      """text/plain\n'
        "      typed doc string content\n"
        '      """\n'
    )

    assert step.docstring is not None
    assert step.docstring.content.strip() == "typed doc string content"
    assert step.docstring.mediatype == "text/plain"
    assert step.docstring.delimiter == '"""'
