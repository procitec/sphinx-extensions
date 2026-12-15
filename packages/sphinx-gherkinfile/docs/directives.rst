Directives
==========

Use ``gherkinfile`` to render an existing feature. The directive accepts one
path and no body. This example reads the following file from the source directory.

.. literalinclude:: login.feature
   :language: text

Insert the following directive where the scenario should appear.

.. literalinclude:: example.inc
   :language: rst

Rendered example
----------------

.. include:: example.inc

The extension tracks the feature as a build dependency. Rules, backgrounds,
examples, data tables and doc strings are read from the same file. For
inline scenarios and file generation use ``sphinx-gherkin-feature``.
