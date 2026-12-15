Configuration
=============

To validate scenarios and export them after a successful build, add these
settings to ``conf.py``.

.. code-block:: python

   gherkin_feature_write_file = True
   gherkin_feature_output_dir = "features"
   gherkin_feature_lint = True
   gherkin_feature_lint_indent_size = 4

Naming and output
-----------------

``gherkin_feature_filename_regex``
    The default pattern ``^[a-z0-9_]+$`` allows lowercase letters, digits
    and underscores. Use ``login_ok`` for a file named ``login_ok.feature``.
``gherkin_feature_write_file``
    Defaults to ``False``. Enable it to save collected scripts.
``gherkin_feature_output_dir``
    Defaults to ``"gherkin"``. Relative paths start at the builder output
    directory. An absolute path selects a separate destination.

Validation
----------

``gherkin_feature_lint``
    Defaults to ``False``. Enable to report lint findings as Sphinx warnings.
    Run sphinx-build with ``-W`` to fail a build on warnings.
``gherkin_feature_lint_indent_size``
    Indentation step in spaces, default 4.

Highlighting
------------

``gherkin_feature_highlight``
    Defaults to ``True``. Disable to render plain text.
``gherkin_feature_pygments_language``
    Lexer name used on code blocks, default ``"gherkin-feature"``.
``gherkin_feature_register_lexer``
    Defaults to ``True``. Disable when supplying a different lexer.
``gherkin_feature_lexer_aliases``
    Defaults to ``["gherkin-feature"]``. The configured language is also
    registered when the bundled lexer is enabled.
