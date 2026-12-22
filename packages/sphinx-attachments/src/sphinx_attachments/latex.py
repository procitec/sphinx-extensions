"""Generate self-contained LaTeX projects for PDF engines supporting embedfile."""

import shutil
from collections import Counter
from pathlib import Path

from docutils import nodes
from sphinx.util import logging

log = logging.getLogger(__name__)
ENGINES = {"pdflatex", "lualatex"}


def pdf_string(value):
    # Let hyperref encode /UF and /Desc. User-supplied TeX metacharacters
    # never reach the generated document as executable markup.
    return "".join(rf"\unichar{{{ord(char)}}}" for char in value)


def embed(app, doctree, files):
    if not app.config.attachments_embed_pdf:
        return
    selected = [use for use in files if not use.illustration or app.config.attachments_embed_images]
    if not selected:
        return
    if app.config.latex_engine not in ENGINES:
        log.warning(
            "Cannot embed attachments with %s. Use pdflatex or lualatex, or disable attachments_embed_pdf.",
            app.config.latex_engine,
            type="attachments",
            subtype="latex_engine",
        )
        return

    if not app.registry.has_latex_package("embedfile"):
        app.add_latex_package("embedfile", after_hyperref=True)
    directory = Path(app.outdir) / "sphinx-attachments"
    directory.mkdir(exist_ok=True)
    names = Counter(use.path.name for use in selected)
    commands = []
    reserved = set(names)
    for number, use in enumerate(selected, 1):
        # Reuse the Sphinx download directory ID as a portable staging name.
        key = Path(use.filename).parent.name
        staged = directory / f"{key}.bin"
        shutil.copyfile(use.path, staged)
        name = use.path.name
        # The PDF name tree needs distinct keys. Keep the original /UF.
        spec = name
        if not name.isascii() or names[name] > 1:
            spec = f"{number}-" + name.encode("ascii", "replace").decode().replace("?", "_")
            while spec in reserved:
                spec = "-" + spec
            reserved.add(spec)
        spec_hex = spec.encode("ascii").hex()
        commands.append(
            rf"\embedfile[stringmethod=psd,filespec={{\csname pdf@unescapehex\endcsname{{{spec_hex}}}}},"
            rf"ucfilespec={{{pdf_string(name)}}},desc={{{pdf_string(use.title or name)}}}]"
            rf"{{sphinx-attachments/{staged.name}}}"
        )
    doctree += nodes.raw("", "\n".join(commands), format="latex")
