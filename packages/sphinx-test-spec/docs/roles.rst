Cross-references and resources
==============================

Use ``:test:case:`` to reference a case and ``:test:action:`` to reference
an action. Give actions stable IDs when they are referenced from other pages.

.. code-block:: rst

   Repeat :test:action:`sign-in` from :test:case:`dashboard`.

Use ``:test:file:`` to record a resource. It does not check the file on disk.
Place ``test:filelist`` where you want the list of resources to appear.

.. code-block:: rst

   Open :test:file:`accounts/example.csv` in the import dialog.

   .. test:filelist::

See :doc:`builders` for the exported resource list.
