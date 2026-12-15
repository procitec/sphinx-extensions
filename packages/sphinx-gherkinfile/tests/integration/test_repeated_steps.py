from __future__ import annotations

import re


def test_gherkinfile_directive_renders_feature_file(sphinx_build):
    result = sphinx_build("repeated-steps")
    text = result.text

    assert "a second precondition" in text
    assert "a third precondition" in text
    assert "starts a chat" in text
    assert "enters" in text
    assert "the systems adds a new prompt" in text


def test_step_keywords_are_rendered_without_colon_and_wildcard_as_and(sphinx_build):
    result = sphinx_build("repeated-steps")

    text = result.text

    assert "Given a first precondition" in text
    assert "And a second precondition" in text
    assert "And a third precondition" in text
    assert "When the user does login to the system" in text
    assert "Then the system repeats the text in the chat" in text

    assert not re.search(r"\b(Given|When|Then|And)\s*:\s", text)
