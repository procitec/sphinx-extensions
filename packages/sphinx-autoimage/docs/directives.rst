Directives
==========

Use ``autoimage`` for an image and ``autofigure`` for an image with a caption
or legend. Both accept the corresponding standard image or figure options.
Supply a path as the argument. Each value in ``:scale-for:`` is a percentage.

.. literalinclude:: example.inc
   :language: rst

Rendered example
----------------

.. include:: example.inc

Scale selection
---------------

A builder name takes priority over its format. A local ``:scale-for:``
entry overrides the legacy form such as ``:scale-html:`` for the same key.
Next comes ``:scale:``, followed by the configured builder, format and
finally the configured wildcard. The ``:margin:`` option applies only to
``autofigure`` and overrides the default margin on the HTML figure element.
