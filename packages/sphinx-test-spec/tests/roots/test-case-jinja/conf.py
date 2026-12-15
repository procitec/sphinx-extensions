extensions = ["sphinx_test_spec"]
testspec_context = {"testspec_code": '\n    .. code-block::\n\n        import sys\n        print(f"{}")\n    '.format}
project = "sphinx-test-spec test docs"
language = "en"
exclude_patterns = ["_build"]
html_domain_indices = False
