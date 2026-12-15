Directives
==========

Use ``gherkin:feature`` when the documentation owns the scenario.
Supply a non-empty script and a required ``:filename:`` without the
``.feature`` suffix. The name is required even if file output is disabled.

.. literalinclude:: example.inc
   :language: rst

Rendered example
----------------

.. include:: example.inc

File output
-----------

This guide enables linting and export. The example creates
``gherkin/login.feature`` under the HTML output directory. Choose distinct
names for different scripts. The extension adds a final newline before
linting or writing. To document files maintained by your test suite, use
``sphinx-gherkinfile`` instead.
