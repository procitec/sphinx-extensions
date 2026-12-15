from pathlib import Path

import pytest

from gherkin_lint.gherkin_lint import GherkinLint, OutputManager


@pytest.mark.parametrize(
    ("root", "indent", "count", "expected"),
    [
        ("test-and-used", 2, 1, [("and.feature", 8, "AND_KEYWORD_ERROR")]),
        (
            "test-background",
            2,
            2,
            [
                ("feature_background.feature", 9, "BACKGROUND_POSITION_ERROR"),
                ("rule_background.feature", 19, "BACKGROUND_POSITION_ERROR"),
            ],
        ),
        (
            "test-comments",
            2,
            1,
            [("comment.feature", 16, "INDENTATION_ERROR"), ("comment.feature", 20, "COMMENT_SPACING_ERROR")],
        ),
        (
            "test-descriptions",
            2,
            2,
            [
                ("doc_descriptions.feature", 7, "FREE_DESCRIPTION_ERROR"),
                ("doc_descriptions.feature", 8, "FREE_DESCRIPTION_ERROR"),
            ],
        ),
        (
            "test-empty-steps",
            2,
            3,
            [
                ("given_empty.feature", 8, "EMPTY_STEP_ERROR"),
                ("repetition_empty.feature", 6, "EMPTY_STEP_ERROR"),
                ("repetition_when_empty.feature", 10, "EMPTY_STEP_ERROR"),
                ("repetition_when_empty.feature", 8, "WHEN_THEN_SEQUENCE_ERROR"),
            ],
        ),
        ("test-features-ok", 2, 2, []),
        ("test-features-one-only", 2, 1, [("second.feature", 10, "FEATURE_KEYWORD_ERROR")]),
        ("test-given-check", 2, 1, [("given.feature", 7, "GIVEN_ENDING_ERROR")]),
        (
            "test-indent-3",
            2,
            1,
            [
                ("indent_3.feature", 4, "INDENTATION_ERROR"),
                ("indent_3.feature", 7, "INDENTATION_ERROR"),
                ("indent_3.feature", 8, "INDENTATION_ERROR"),
            ],
        ),
        ("test-indent-4", 4, 1, []),
        (
            "test-indent-rule-and-scenarios",
            2,
            1,
            [
                ("indent_rule_and_scenarios.feature", 16, "INDENTATION_ERROR"),
                ("indent_rule_and_scenarios.feature", 17, "INDENTATION_ERROR"),
                ("indent_rule_and_scenarios.feature", 18, "INDENTATION_ERROR"),
            ],
        ),
        (
            "test-indent-scenarios",
            2,
            1,
            [
                ("indent_scenarios.feature", 3, "INDENTATION_ERROR"),
                ("indent_scenarios.feature", 4, "INDENTATION_ERROR"),
                ("indent_scenarios.feature", 6, "INDENTATION_ERROR"),
                ("indent_scenarios.feature", 7, "INDENTATION_ERROR"),
                ("indent_scenarios.feature", 8, "INDENTATION_ERROR"),
            ],
        ),
        (
            "test-keyword-titles",
            2,
            1,
            [
                ("keyword_title.feature", 1, "DESCRIPTION_ERROR"),
                ("keyword_title.feature", 6, "DESCRIPTION_ERROR"),
                ("keyword_title.feature", 10, "DESCRIPTION_ERROR"),
                ("keyword_title.feature", 12, "DESCRIPTION_ERROR"),
            ],
        ),
        ("test-scenario-blocks", 2, 2, [("when_block_no_space.feature", 6, "STEP_BLOCK_SEPARATION_ERROR")]),
        (
            "test-scenario-outline-example",
            2,
            4,
            [
                ("add_newline.feature", 12, "SCENARIO_OUTLINE_EXAMPLES_ERROR"),
                ("no_indent.feature", 11, "SCENARIO_OUTLINE_EXAMPLES_ERROR"),
                ("no_newline.feature", 9, "SCENARIO_OUTLINE_EXAMPLES_ERROR"),
            ],
        ),
        (
            "test-keyword-repetition",
            2,
            2,
            [
                ("block_repeat.feature", 22, "STEP_KEYWORD_REPETITION_WARNING"),
                ("block_repeat.feature", 25, "STEP_KEYWORD_REPETITION_WARNING"),
                ("block_repeat.feature", 20, "WHEN_THEN_SEQUENCE_ERROR"),
                ("repeated.feature", 6, "STEP_KEYWORD_REPETITION_WARNING"),
                ("repeated.feature", 10, "STEP_KEYWORD_REPETITION_WARNING"),
                ("repeated.feature", 12, "STEP_KEYWORD_REPETITION_WARNING"),
                ("repeated.feature", 9, "WHEN_THEN_SEQUENCE_ERROR"),
            ],
        ),
        ("test-when-then-sequence", 2, 1, [("when_block.feature", 11, "WHEN_THEN_SEQUENCE_ERROR")]),
        (
            "test-whitespace",
            2,
            4,
            [
                ("eof.feature", 7, "EOF_ERROR"),
                ("multiple_newlines.feature", 9, "EOF_ERROR"),
                ("tab.feature", 4, "WHITESPACE_ERROR"),
                ("trailing_whitespace.feature", 5, "WHITESPACE_ERROR"),
            ],
        ),
    ],
)
def test_rules(root, indent, count, expected, tmp_path, caplog):
    files = sorted((Path(__file__).parents[1] / "roots" / root).glob("*.feature"))
    assert len(files) == count
    log = tmp_path / "linter.log"
    output = OutputManager(logfile=log, verbosity=2)
    lint = GherkinLint(indent_size=indent, logger=output.logger)
    findings = []
    with caplog.at_level("WARNING"):
        for path in files:
            errors = lint.lint_file(path)
            output.print_results(path, errors)
            findings.extend((path.name, e["line"], e["type"]) for e in errors)
        output.print_summary(len(findings), len(files))
    assert log.stat().st_size > 0
    assert sorted(findings) == sorted(expected)
    assert len([r for r in caplog.records if r.levelname == "WARNING"]) == len(expected)
