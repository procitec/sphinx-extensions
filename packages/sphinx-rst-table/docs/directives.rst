Directives
==========

Nest ``tbl:row`` inside ``tbl:tbl`` and ``tbl:col`` inside each row.
Separate nested blocks with a blank line. The required table argument
identifies the table for cross-references.

.. literalinclude:: example.inc
   :language: rst

Rendered example
----------------

.. include:: example.inc

Table options
-------------

Use ``:columns:`` for the number of content columns or supply relative widths
such as ``:widths: 40, 60``. Include any automatic numbering column in the
widths. Use ``:header-rows:`` for the number of leading header rows.
The older ``:headers:`` option is deprecated. Use ``:title:`` to display the
table argument as a caption. All three directives accept ``:class:``.

Rows and cells
--------------

Add ``:id:`` to a row for a stable reference. Each cell accepts text as an
argument or a body containing reStructuredText, including lists and images.
Use ``:colspan:`` and ``:rowspan:`` to span cells. Omit cells already covered
by a span.

.. code-block:: rst

   .. tbl:row::

      .. tbl:col::
         :colspan: 2

         * Compile the sources.
         * Run the tests.
