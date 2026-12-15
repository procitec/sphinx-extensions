Command-line options
====================

.. code-block:: console

   $ gherkin-lint --indent-size 2 -v --logfile checks.log login.feature

``--indent-size N``
    Set the indentation step in spaces. The default is 4. With a step of 2,
    indent steps two spaces below their scenario and scenarios two spaces
    below their enclosing Rule.
``-v``, ``--verbose``
    Increase output verbosity. Use ``-vv`` to include debug messages.
``--logfile PATH``
    Write the report to a file. Choose a writable destination.
``-h``, ``--help``
    Print the available arguments and exit.

This is a standalone command. When linting inline feature blocks in Sphinx,
enable ``gherkin_feature_lint`` in the sphinx-gherkin-feature extension and
match its ``gherkin_feature_lint_indent_size`` to your CLI setting.
