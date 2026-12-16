PROCITEC HTML theme
===================

.. important::

   Only PROCITEC GmbH and its employees acting for the company may use
   this theme. Everyone may read the published guides. See the license below.

Install the theme wheel alongside Sphinx. Select the theme in ``conf.py``.
Sphinx discovers it automatically through the installed entry point.

.. code-block:: python

   html_theme = "procitec"

The default layout uses the PROCITEC logo and a maximum width of 1120 px.
For a go2signals manual with large diagrams, add the following settings.

.. code-block:: python

   html_theme_options = {
       "brand": "go2signals",
       "wide": True,
   }

Display options
---------------

.. list-table::
   :header-rows: 1

   * - Option
     - Default
     - Effect
   * - ``brand``
     - ``"procitec"``
     - Select the PROCITEC or go2signals logo.
   * - ``wide``
     - ``False``
     - Allow up to 1600 px for the page while keeping paragraphs readable.
   * - ``sticky_sidebar``
     - ``True``
     - Keep navigation in view on larger screens.
   * - ``show_version``
     - ``True``
     - Show the release or version below the project name.
   * - ``show_breadcrumbs``
     - ``True``
     - Show the path to the current chapter.
   * - ``show_navigation``
     - ``True``
     - Link to adjacent chapters where available.

Local assets
------------

The wheel includes Inter, both logos and the Alabaster overrides. Use
``html_logo`` to replace the selected logo with a project image.

.. note::

   To build a self-contained site, keep custom assets local too.
   The theme supports the HTML and SingleHTML builders.

Theme license
-------------

.. literalinclude:: ../LICENSE
   :language: text
