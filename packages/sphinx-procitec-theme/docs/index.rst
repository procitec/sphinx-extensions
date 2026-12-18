PROCITEC HTML theme
===================

.. important::

   Only PROCITEC GmbH and its employees acting for the company may use
   this theme. Everyone may read the published guides. See the license below.

.. only:: workspace_site

   Live demos
   ----------

   Switch between **Auto**, **Light** and **Dark** on any demo page.
   Select a variant above the sample manual. Open **Show conf.py** to
   see the exact settings used to build it.

   * `Brands <demos/procitec/index.html>`_ compares PROCITEC and go2signals.
   * `Headings and lists <demos/plain/index.html>`_ shows line colors, uppercase headings and list markers.
   * `Tables <demos/marp/index.html>`_ compares Marp, subtle and unstriped rows.
   * `Layout <demos/standard/index.html>`_ compares page width, sidebar, search and chapter navigation.

Getting started
---------------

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

Color schemes
-------------

Use the light default for a desktop application that supplies its own CSS.
For a browser, follow the system setting with

.. code-block:: python

   html_theme_options = {"color_scheme": "auto"}

The theme always writes both palettes. The page loads
``_static/procitec-light.css`` first. The ``dark`` setting adds
``_static/procitec-dark.css`` for screens. With ``auto``, that second
sheet applies only when the browser matches ``prefers-color-scheme: dark``.
Printing keeps the light palette. No JavaScript is needed for color selection.
Both brands keep their original logos on a white backing. Dark code blocks
use Monokai token colors.

QLiteHtmlBrowser
~~~~~~~~~~~~~~~~

Build with ``color_scheme="light"`` and bundle the entire ``_static`` directory.
Read the generated dark CSS as UTF-8 text. Pass its contents to ``setCSS()``
before loading the first page. For example, with a URL already displayed:

.. code-block:: cpp

   const auto palette = browser.palette();
   const bool dark = palette.color(QPalette::Text).lightness()
                   > palette.color(QPalette::Base).lightness();
   QString css = applicationCss;
   if (dark)
       css += "\n" + darkCss;
   browser.setCSS(css);
   browser.reload();

Keep any existing application CSS in ``applicationCss`` because ``setCSS()``
replaces the external CSS string. When switching back to light, send only
the application CSS (an empty string if unused). If the page came from
``setHtml()``, call it again with the original content and base URL instead
of reloading the URL. The two palettes have literal colors and no media
queries. Browser-specific layout features such as sticky positioning
still depend on the renderer.

Heading styles
--------------

Headings use ``"plain"`` by default. To add full-width rules below second-
and third-level headings, set the following option in ``conf.py``.

.. code-block:: python

   html_theme_options = {"heading_style": "underline"}

The rule below H2 is red (2 px) and the one below H3 is light gray (1 px).
To select individual levels, supply ``underline_headings`` in ``conf.py``.

.. code-block:: python

   html_theme_options = {
       "red_headings": [1],
       "underline_headings": [1, 2, 3],
   }

In this example, only H1 has red text. H1 and H2 have a red rule
(2 px, ``#E40046``), and H3 has a light gray rule (1 px, ``#D7DADD``).
H4 through H6 also use the gray rule when selected. The rules span the
content width and leave sidebar headings unchanged.

An explicit list overrides ``heading_style``. Use ``[]`` to disable all
rules, or omit the list to keep the existing style settings.

To display H1 through H3 in uppercase, set ``uppercase_headings`` to
``True``. This works independently of ``heading_style``. For example,
to enable both options, use the following configuration.

.. code-block:: python

   html_theme_options = {
       "heading_style": "underline",
       "uppercase_headings": True,
   }

CSS changes only the displayed headings. Source text, anchor IDs and
sidebar labels retain their original spelling.

Red headings and inline text
----------------------------

Set ``red_headings`` to a list of HTML heading levels from 1 through 6.
The default ``[1]`` colors only the page title. Use ``[1, 2]`` for H1
and H2, ``[2, 4]`` for H2 and H4, or ``[]`` to disable red headings.
The setting works independently of underlining and capitalization.

.. code-block:: python

   html_theme_options = {
       "red_headings": [1, 2],
       "red_list_markers": True,
       "table_striping": "marp",
   }

Use the ``:red:`` role to highlight a word or phrase in a paragraph,
list item or table cell. The theme registers this role automatically for
HTML and SingleHTML. For other builders, add ``"sphinx_procitec_theme"``
to ``extensions`` so the text is preserved even without the theme CSS.

.. code-block:: rst

   Save the configuration :red:`before restarting` the application.

Save the configuration :red:`before restarting` the application.

Table rows
----------

Regular tables use the md-slides shade on every second body row by default.
Choose ``"subtle"`` for a lighter background or ``"off"`` for
unstriped rows. This setting leaves the table header unchanged.

.. list-table::
   :header-rows: 1

   * - Mode
     - Alternate row color
   * - ``subtle``
     - ``#FBFBFC``
   * - ``marp``
     - ``#F5F6F7`` (default)
   * - ``off``
     - No alternating background

Display options
---------------

.. list-table::
   :header-rows: 1

   * - Option
     - Default
     - Effect
   * - ``red_headings``
     - ``[1]``
     - Select the heading levels that use PROCITEC red.
   * - ``red_list_markers``
     - ``False``
     - Color bullets and ordered list numbers in PROCITEC red, including nested lists.
       The text and sidebar keep their usual colors.
   * - ``table_striping``
     - ``"marp"``
     - Choose ``"subtle"``, ``"marp"`` or ``"off"`` for regular tables.
   * - ``heading_style``
     - ``"plain"``
     - Use ``"underline"`` to separate sections with horizontal lines.
   * - ``underline_headings``
     - From ``heading_style``
     - Select levels 1 through 6 independently of the heading text color.
   * - ``uppercase_headings``
     - ``False``
     - Display H1, H2 and H3 in uppercase in the document body.
   * - ``color_scheme``
     - ``"light"``
     - Choose ``"light"``, ``"dark"`` or ``"auto"``. See `Color schemes`_.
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
