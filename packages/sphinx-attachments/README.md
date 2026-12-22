# sphinx-attachments

Use local files in Sphinx as downloads, illustrations or highlighted code.
SimplePDF, pdfLaTeX and LuaLaTeX embed originals by default. Add
`.. attachment-list::` to enable the PDF table and numbered links. Qt Help packages the originals in the compiled help
file and supports custom link schemes via `attachments_qthelp_prefix`.
No requirements database is needed.

Install `sphinx-attachments` and add the extension to `conf.py`.

```python
extensions = ["sphinx_attachments"]
attachments_sources = ["attachments", "../shared/attachments"]
```

```rst
.. attachment-code:: US_001/export.xml
   :linenos:

.. attachment-list::
```

See the [guide](docs/index.rst) for examples and build options.

## License

[MIT](LICENSE)
