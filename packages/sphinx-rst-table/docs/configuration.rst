Configuration
=============

To add a leading number column and increment the table counter across tables,
set these options in ``conf.py``.

.. code-block:: python

   rst_table_autonumber = True
   rst_table_autonumber_reset_on_table = False

``rst_table_autonumber``
    Disabled by default. When enabled the extension adds the number column
    to the content columns specified by ``:columns:``.
``rst_table_autonumber_reset_on_table``
    Defaults to ``True``. Reset the table counter for each new table.
    With ``False``, the table counter advances while the row counter starts
    over for each table.
