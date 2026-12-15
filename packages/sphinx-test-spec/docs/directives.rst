Directives
==========

Create a case for each behavior you want to verify. Use a stable identifier
so result files can still be matched after you edit the title.

.. literalinclude:: example.inc
   :language: rst

Rendered example
----------------

.. include:: example.inc

Cases and steps
---------------

``test:case``
    Supply a title and nest the actions in the body. The title becomes
    a section heading. The case ID contributes to the manifest identifier.
``test:action``
    Each action creates a row. Write the operator instruction as the argument.
``test:reaction``
    Nest the expected result under its action. Omitting the reaction leaves
    the expected result cell empty.

All three accept ``:class:`` and ``:id:``. Action and reaction identifiers
are recorded in the manifest as ``action_id`` and ``reaction_id``.

Resources
---------

``test:filelist`` lists paths recorded by the ``:test:file:`` role. It accepts
``:class:`` and ``:filter:``. See :doc:`roles` for an example.

Additional form fields
----------------------

Use ``test:choice`` for a single selection and ``test:comment`` for a multiline
note outside a case. Each needs a unique ``:id:`` and accepts ``:class:``.
Supply one choice per line. The comment field defaults to four rows.

.. code-block:: rst

   .. test:choice:: Operating system
      :id: operating-system

      Linux
      Windows

   .. test:comment:: Notes
      :id: notes
      :rows: 6

See :doc:`manual_results` for the PDF workflow.
