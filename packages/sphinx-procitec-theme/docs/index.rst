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
       "body_max_width": None,
       "body_min_width": 600,
       "text_max_width": None,
       "sidebarwidth": 260,
       "show_search": False,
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
   * - ``body_max_width``
     - ``1120``
     - Maximum page width including navigation. Use ``None`` for the full browser width.
   * - ``body_min_width``
     - ``0``
     - Minimum content width. A positive value can require horizontal scrolling on small screens.
   * - ``text_max_width``
     - ``"74ch"``
     - Limit the line length of paragraphs. Use ``None`` to remove the limit.
   * - ``sidebarwidth``
     - ``260``
     - Width of the left column. The gap to the content is 32 px.
   * - ``nosidebar``
     - ``False``
     - Hide the entire sidebar and reclaim its space.
   * - ``show_search``
     - ``True``
     - Show the sidebar search field in HTML. Hiding it leaves the search page and index available.
   * - ``sticky_sidebar``
     - ``True``
     - Keep the logo, project details and search visible while the contents scroll.
   * - ``show_version``
     - ``True``
     - Show the release or version below the project name.
   * - ``show_breadcrumbs``
     - ``True``
     - Show the path to the current chapter.
   * - ``show_navigation``
     - ``True``
     - Link to adjacent chapters where available.

Numeric widths are pixels. The previous ``wide=True`` setting becomes
``body_max_width=1600``. Use the default sidebar templates to control
search with ``show_search``. SingleHTML omits the search field.

On screens wider than 780 px, long contents lists scroll independently.
Short lists need no scrollbar. On very short screens the sidebar itself
can also scroll so that every control remains accessible. Set
``sticky_sidebar`` to ``False`` to scroll the sidebar with the page.
On narrow screens navigation follows the document.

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
