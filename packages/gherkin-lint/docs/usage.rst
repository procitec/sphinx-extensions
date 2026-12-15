Check a feature file
====================

Save this example as ``login.feature`` with a final newline.

.. literalinclude:: login.feature
   :language: text

Run the linter in the directory containing the file.

.. code-block:: console

   $ gherkin-lint login.feature

Pass several paths separated by spaces to check multiple files. Use
``python -m gherkin_lint`` if the executable is outside your shell search path.

Reading the report
------------------

The linter reports line numbers and rule names. For example, ending the
scenario after the Given step triggers ``GIVEN_ENDING_ERROR``. Add an action
and an observable outcome. Keep a top-level Scenario aligned with Feature.

For CI, check that the expected files exist before invoking the command.
Lint findings return exit code 1. A missing file is logged and skipped and
does not by itself make the command fail.
