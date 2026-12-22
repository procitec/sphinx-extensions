sphinx-attachments
==================

Publish selected local files alongside your documentation. Authors can link a
file, display it as an illustration or show text from it in a code block.
Only explicitly referenced files are registered.

Quick start
-----------

Install ``sphinx-attachments`` in the environment that builds your documentation.
In ``conf.py``, add the extension and the directories containing your files.

.. code-block:: python

   extensions = ["sphinx_attachments"]
   attachments_sources = ["attachments", "../shared/attachments"]
   attachments_embed_pdf = True
   attachments_embed_images = True

The last two settings show the defaults. The default search list is empty.
The extension loads ``sphinx_autoimage`` automatically. It can also be present
in your extension list.

File lookup
-----------

Use relative paths with forward slashes. Sphinx checks the directory of the
current source document first, then each source directory in order. Relative
roots start at the Sphinx source directory. Absolute roots are allowed. On
Windows, keep files on the same drive as the sources. Subdirectories such as
``US_001`` are ordinary path components. Lookup never searches recursively.

Missing or unreadable files produce a warning with the source location.
Use ``-W`` to fail the build on warnings. Files are tracked as dependencies.
After changing the search order on disk by adding a higher-priority copy,
use ``-E`` to repeat lookup from scratch. Use trusted sources, as relative
paths may include parent directories.

Text and source code
--------------------

.. code-block:: rst

   .. attachment-code:: US_001/interface.xml
      :language: xml
      :caption: Request format
      :linenos:
      :lines: 2-8
      :emphasize-lines: 2,4

   .. attachment-code:: notes.txt
      :encoding: latin-1
      :language: text

The directive uses Sphinx's ``literalinclude`` options except ``:diff:``.
By default Pygments selects a language from the filename and falls back
to plain text. Use ``:language: text`` to disable highlighting. Encoding
defaults to the Sphinx source encoding. Line numbers for emphasis refer to
the displayed excerpt. An empty ``:caption:`` uses the filename.

.. important::

   Even when only a few lines are shown, the **entire original file** is
   available below the listing in HTML and embedded by default in PDF output.
   Remove private data from the source file before publishing.

Links and descriptions
----------------------

.. code-block:: rst

   See :attachment:`sample.csv` or :attachment:`Example data <sample.csv>`.

   .. attachment:: interface.pdf
      :title: Interface specification

      Includes the field definitions.

   .. attachment:: archive.zip
      :hidden:

The short role displays the filename. A title overrides the display text.
The directive accepts a description in reStructuredText. The hidden option
suppresses local output but still publishes the file.

Illustrations
-------------

.. code-block:: rst

   .. attachment-image:: overview.png
      :scale: 75%
      :scale-for: html=100, simplepdf=60

   .. attachment-figure:: US_001/dialog.png
      :width: 80%
      :align: center
      :margin: 0

      Export dialog

Image and figure options follow sphinx-autoimage. Only the attachment search
paths are used. PDF output shows the filename below each image and after
each figure caption. With a PDF index, the clickable number jumps to the same
index row whenever the file is used again, even across chapters. Any
explicit image target remains independent of the marker.

To offer an illustration as an HTML download, also reference the
file using the attachment role or directive.

File index and output
---------------------

Place ``.. attachment-list::`` on its own line where you want the list.
The directive generates no heading. The list includes hidden
files and code listings across all source documents. The PDF and Qt Help indexes
also include files used solely as illustrations. Entries are sorted by title or filename and grouped by
resolved file path. The first explicit title in document-name and source
order wins. Give files with identical names distinct titles.

* For HTML and SingleHTML, copy the complete output including ``_downloads``
  and ``_images``. Build into an empty directory for release, as old files
  can survive incremental builds.
* For SimplePDF, install sphinx-simplepdf and its WeasyPrint requirements and build
  with ``-b simplepdf``. Open the viewer's attachments panel to extract files.
  Numbered links jump to the file index within the same PDF.
  Set ``attachments_embed_images = False`` to omit image-only originals,
  or ``attachments_embed_pdf = False`` to disable all embedding by this extension.
  Distribute the PDF itself. Intermediate HTML refers to local source files.
* For LaTeX, see the build instructions below.
* Other non-HTML builders show text labels and native code blocks. Support
  for image formats depends on the builder.

Qt Help and custom viewers
--------------------------

Build with ``sphinx-build -b qthelp docs build/qthelp``, then compile the
generated ``.qhp`` with ``qhelpgenerator``. The extension registers each
original in the project, including explicitly selected JavaScript files.
Keep the entire build directory until compilation. The resulting ``.qch``
contains the data and can be distributed without the source tree.

.. code-block:: python

   qthelp_namespace = "org.example.manual"
   attachments_qthelp_dir = "_static/attachments"
   attachments_qthelp_prefix = "qthelp://"

The last two options show the defaults. Reserve a dedicated directory below
``_static``. Sphinx assigns each source a subdirectory so identical filenames
can coexist. The original filename is preserved. Build in an empty directory
when changing the storage location or preparing a release.

Links have the CSS class ``attachment``. The role, the visible directive,
the index and the labels below code, images and figures all use the same
URL convention. Hidden attachments remain available in the index.
Ordinary navigation, image targets and the Qt Help namespace are unchanged.

The following examples abbreviate the Sphinx subdirectory as ``HASH``.

.. code-block:: text

   qthelp://org.example.manual/doc/_static/attachments/HASH/export.xml
   attachment://org.example.manual/doc/_static/attachments/HASH/export.xml
   app://viewer/open/_static/attachments/HASH/export.xml

* By default the first link can go directly to ``QHelpEngineCore::fileData()``.
* Set ``attachments_qthelp_prefix = "attachment://"`` for the second link.
  A scheme alone preserves the normalized namespace and virtual folder.
* Set ``attachments_qthelp_prefix = "app://viewer/open/"`` for the third.
  A complete base replaces the scheme, namespace and virtual folder.
  Map this base back to ``qthelp://org.example.manual/doc/`` in the viewer.
  Do not include the storage directory in the prefix.

For a scheme-only override the viewer can intercept a click as follows.

.. code-block:: cpp

   QUrl resource = clickedUrl;
   if (resource.scheme() == "attachment"
       && resource.host() == "org.example.manual"
       && resource.path().startsWith("/doc/_static/attachments/")) {
       resource.setScheme("qthelp");
       const QByteArray bytes = helpEngine->fileData(resource);
       // Hand the data to the application's attachment handler.
   }

The viewer decides how to present the data. A custom scheme requires a
matching handler. To open a file externally, check its type, write it to
a unique temporary location and keep it available for the external viewer.
Do not pass the custom URL directly to the desktop.

PDF via LaTeX
-------------

Use the same roles, directives and configuration as for SimplePDF. The LaTeX
builder stages the original bytes and emits the embedding commands. The TeX
engine creates the final PDF. No PDF post-processing is required.

.. code-block:: python

   extensions = ["sphinx_attachments"]
   latex_engine = "pdflatex"  # or "lualatex"
   attachments_embed_pdf = True
   attachments_embed_images = True

Install a Sphinx-compatible TeX distribution, including ``embedfile.sty``,
the fonts and language packs used by your project. Run ``kpsewhich embedfile.sty``
to check for the package. For a one-step build with Make and latexmk, run
the following from your project root.

.. code-block:: console

   $ sphinx-build -M latexpdf docs _build -W

For separate CI stages, run ``sphinx-build -W -b latex docs _build/latex``,
transfer the **entire** LaTeX output directory, including
``sphinx-attachments/``, and run ``make -C _build/latex all-pdf``. The
intermediate files use opaque names. The viewer's attachment panel uses
the original Unicode filenames. Legacy PDF readers may show a numbered
ASCII fallback for duplicate or non-ASCII names.

Each manual in ``latex_documents`` has independent files and an optional index.
Hidden entries count as references. Repeated links and repeated illustrations
share one embedded original. The same embedding switches apply to both PDF
builders. With a different engine such as XeLaTeX, disable embedding with
``attachments_embed_pdf = False`` to suppress the embedding warning. An unsupported engine otherwise triggers a warning that fails
a build using ``-W``.

Use PNG, JPEG or PDF for inline illustrations. For SVG this guide enables
``sphinx.ext.imgconverter`` and uses ImageMagick with SVG support. The
converted image appears on the page and the original SVG is embedded.

Numbered references in PDF
--------------------------

Embedding works independently of the index. In SimplePDF and LaTeX PDFs,
``.. attachment-list::`` adds only a table at that location. Supply your own
heading if desired. The extension never appends a list automatically.

* With embedding enabled and no list directive, the original files remain
  available in the PDF viewer. Labels and filenames appear without numbers
  or internal links.
* With ``attachments_embed_pdf = False``, a list directive produces no output.
  Any heading written separately in the source remains visible.
* With embedding enabled and a list directive, only embedded files get
  numbered rows and links. An empty index produces no table.

.. code-block:: rst

   See :attachment:`Interface specification <interface.pdf>`.

   .. attachment-code:: export.xml
      :language: xml

   Attachments
   -----------

   .. attachment-list::

With just these two files the sentence reads “See Interface specification
[Attachment 2].” The code block is followed by “export.xml [Attachment 1]”.
Selecting a bracketed number jumps to its row in the table.

.. list-table::
   :header-rows: 1
   :widths: 12 44 44

   * - No.
     - Description
     - Filename
   * - A1
     - —
     - export.xml
   * - A2
     - Interface specification
     - interface.pdf

With ``language = "de"``, markers read ``[Anlage 1]`` and the columns are
``Nr.``, ``Bezeichnung`` and ``Dateiname``. Other languages use the English
labels. Choose your own section heading when placing the directive.

* The same file always gets the same number within a build. Numbers follow
  the sorted index, so adding a file or changing a title can renumber entries.
  A dash indicates a missing title. A code caption describes the listing only.
* A visible ``attachment`` directive also gets a marker. A hidden file has
  a numbered row only. Each image and figure gets a marker, just like
  a code listing. For example, the first illustration in an otherwise empty
  index appears as “overview.png [Attachment 1]”. The original image file is
  embedded once by default, in addition to its visible rendering. Disabling
  image embedding omits image-only rows and markers. An image explicitly
  registered as a download still follows the general embedding setting.
* With multiple lists, all links go to the first one. To open an embedded
  file, use the PDF viewer's attachments panel.
  HTML and SingleHTML retain direct downloads and an unnumbered list.

Working example
---------------

This page uses ``attachments_sources = ["files"]``. The XML example omits
the declaration from the listing. Download the file to see the first line.

.. code-block:: rst

   .. attachment-figure:: flow.svg
      :width: 75%
      :margin: 0

      Export flow

   Try :attachment:`Sample data <sample.csv>`.

   .. attachment-code:: export.xml
      :caption: Export columns
      :linenos:
      :lines: 2-5

   .. attachment:: readme.txt
      :title: Export notes
      :hidden:

   Files
   -----

   .. attachment-list::

.. attachment-figure:: flow.svg
   :width: 75%
   :margin: 0

   Export flow

Try :attachment:`Sample data <sample.csv>`.

.. attachment-code:: export.xml
   :caption: Export columns
   :linenos:
   :lines: 2-5

.. attachment:: readme.txt
   :title: Export notes
   :hidden:

Published files
~~~~~~~~~~~~~~~

.. attachment-list::
