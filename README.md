# Sphinx extensions

Five Sphinx extensions and a standalone Gherkin linter share one uv workspace.

| Documentation | Purpose |
| --- | --- |
| [sphinx-autoimage](https://procitec.github.io/sphinx-extensions/sphinx-autoimage/) | Choose image scales for each Sphinx builder and control figure margins in HTML. |
| [sphinx-gherkin-feature](https://procitec.github.io/sphinx-extensions/sphinx-gherkin-feature/) | Write Gherkin in reStructuredText, lint scenarios and export feature files. |
| [sphinx-gherkinfile](https://procitec.github.io/sphinx-extensions/sphinx-gherkinfile/) | Render existing Gherkin feature files in Sphinx without copying their contents. |
| [sphinx-rst-table](https://procitec.github.io/sphinx-extensions/sphinx-rst-table/) | Build tables with nested directives, merged cells and cross-references to rows. |
| [sphinx-test-spec](https://procitec.github.io/sphinx-extensions/sphinx-test-spec/) | Describe manual tests, record results in PDF forms and export JUnit XML. |
| [gherkin-lint](https://procitec.github.io/sphinx-extensions/gherkin-lint/) | Check Gherkin files for indentation errors and invalid step sequences from the command line. |

[Download wheels](https://github.com/procitec/sphinx-extensions/releases/latest) · [Documentation](https://procitec.github.io/sphinx-extensions/) · [Contributor guide](CONTRIBUTING.md)

From a checkout, run `uv sync --locked --all-packages --all-groups` followed by
`uv run --no-sync python tools/build_docs.py`. Open `build/site/index.html` to browse the guides.
