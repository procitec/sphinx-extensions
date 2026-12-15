Configuration
=============

Search paths
------------

Set ``gherkinfile_dirs`` in ``conf.py``. The default is ``["."]``.

.. code-block:: python

   gherkinfile_dirs = ["../features", "../tests/acceptance"]

Paths are relative to the Sphinx source directory. The first matching file
wins. The source directory is also searched as a final fallback. Absolute
directive arguments bypass the search. If two files have the same name,
include a distinguishing subdirectory in the directive argument.

HTML styling
------------

Register a stylesheet in ``conf.py``.

.. code-block:: python

   html_static_path = ["_static"]
   html_css_files = ["gherkinfile.css"]

For example, reduce the space around each step in ``_static/gherkinfile.css``.

.. code-block:: css

   dl.gherkin.scenario dd > p,
   dl.gherkin-scenario dd > p {
       margin-block: 0.25rem;
   }
