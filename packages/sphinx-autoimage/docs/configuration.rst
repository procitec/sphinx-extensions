Configuration
=============

Set shared defaults in ``conf.py`` and override individual images in the document.

.. code-block:: python

   autoimage_sources = [".", "../shared/images"]
   autoimage_scales = {"html": 100, "latex": 70, "*": 90}
   autoimage_figure_margin = "0.5rem auto"

``autoimage_sources``
    Search directories, default ``"."``. When no file matches, Sphinx
    receives the original URI.
``autoimage_scales``
    Map builder names and formats to percentages. By default no scale is
    imposed. A value of ``None`` disables the scale for that builder.
``autoimage_warn_on_scale_fallback``
    Defaults to ``True``. The wildcard emits one warning per builder and
    format pair. Disable this when wildcard selection is intentional.
``autoimage_default_align``
    Defaults to ``"center"``. An explicit ``:align:`` takes priority.
    Set an empty string to leave alignment to the writer.
``autoimage_auto_height``
    Defaults to ``True``. Append ``height: auto`` to HTML image styles.
    To limit image width, add ``img.sphinx-autoimage { max-width: 100% }``
    to a custom stylesheet.
``autoimage_figure_margin``
    HTML figure margin, default 0. Use an integer for pixels or a CSS
    margin string. The margin belongs to the figure, including its caption.
