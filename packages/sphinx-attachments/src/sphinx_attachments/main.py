from __future__ import annotations

import os
from dataclasses import dataclass, field
from html import escape
from importlib.metadata import version
from pathlib import Path
from typing import ClassVar
from urllib.parse import urlsplit

from docutils import nodes
from docutils.parsers.rst import directives
from pygments.lexers import get_lexer_for_filename
from pygments.util import ClassNotFound
from sphinx import addnodes
from sphinx.directives.code import LiteralInclude
from sphinx.util import logging
from sphinx.util.docutils import ReferenceRole, SphinxDirective
from sphinx_autoimage.main import Autofigure, Autoimage

from . import latex, qthelp

log = logging.getLogger(__name__)


@dataclass
class Use:
    path: Path
    uri: str
    line: int
    title: str = ""
    illustration: bool = False
    filename: str = ""


@dataclass
class Document:
    uses: list[Use] = field(default_factory=list)
    has_list: bool = False


def registry(env) -> dict[str, Document]:
    return env.domaindata.setdefault("sphinx_attachments", {})


def current(env):
    return registry(env).setdefault(env.docname, Document())


def resolve(env, target, line, location, *, title="", illustration=False):
    """Resolve once, retaining a document-relative path for Sphinx collectors."""
    name = target.replace("\\", "/")
    try:
        if not name or name.startswith("/") or urlsplit(name).scheme:
            raise ValueError("expected a relative local file")
        base = Path(env.doc2path(env.docname)).parent
        roots = [base, *(Path(env.srcdir) / root for root in env.config.attachments_sources)]
        for root in roots:
            path = (root / name).resolve()
            if path.is_file():
                with path.open("rb"):
                    pass
                uri = Path(os.path.relpath(path, base)).as_posix()
                env.note_dependency(str(path))
                use = Use(path, uri, line, title, illustration)
                current(env).uses.append(use)
                return use
        env.note_dependency(str(base / name))
        raise FileNotFoundError("file not found")
    except (OSError, ValueError, RuntimeError) as exc:
        log.warning("attachment %r: %s", target, exc, location=f"{location[0]}:{location[1]}", type="attachments")
        return None


def download(use, *, collected=False):
    label = use.title or use.path.name
    node = addnodes.download_reference("", "", nodes.literal("", label), reftarget=use.uri, attachment=True)
    if collected:
        node["filename"] = use.filename
    else:
        node["attachment_path"] = str(use.path)
    return node


class AttachmentRole(ReferenceRole):
    def run(self):
        use = resolve(
            self.env,
            self.target,
            self.lineno,
            self.get_source_info(),
            title=self.title if self.has_explicit_title else "",
        )
        if use is None:
            return [nodes.literal("", self.title)], []
        node = download(use)
        self.set_source_info(node)
        return [node], []


class Attachment(SphinxDirective):
    required_arguments = 1
    final_argument_whitespace = True
    has_content = True
    option_spec: ClassVar = {"title": directives.unchanged_required, "hidden": directives.flag}

    def run(self):
        use = resolve(
            self.env, self.arguments[0], self.lineno, self.get_source_info(), title=self.options.get("title", "")
        )
        if not use:
            return []
        paragraph = nodes.paragraph("", "", download(use))
        self.set_source_info(paragraph)
        if "hidden" in self.options:
            paragraph["attachment_hidden"] = True
            return [paragraph]
        body = nodes.container()
        self.state.nested_parse(self.content, self.content_offset, body)
        return [paragraph, *body.children]


class AttachmentCode(LiteralInclude):
    final_argument_whitespace = True
    option_spec: ClassVar = {key: value for key, value in LiteralInclude.option_spec.items() if key != "diff"}

    def run(self):
        use = resolve(self.env, self.arguments[0], self.lineno, self.get_source_info())
        if not use:
            return []
        self.arguments[0] = use.uri
        if "caption" in self.options and not self.options["caption"]:
            self.options["caption"] = use.path.name
        if "language" not in self.options:
            try:
                self.options["language"] = get_lexer_for_filename(use.path.name).aliases[0]
            except (ClassNotFound, IndexError):
                self.options["language"] = "text"
        return [*super().run(), nodes.paragraph("", "", download(use))]


class Illustration:
    final_argument_whitespace = True

    def run(self):
        env = self.state.document.settings.env
        use = resolve(
            env, self.arguments[0], self.lineno, self.state_machine.get_source_and_line(self.lineno), illustration=True
        )
        if not use:
            return []
        # An absolute filename bypasses autoimage_sources. Restore the exact
        # relative URI (including spaces) before Sphinx collects the image.
        self.arguments[0] = use.path.as_posix()
        result = super().run()
        for item in result:
            image = next(item.findall(nodes.image), None)
            if image is not None:
                image["uri"] = image["autoimage_original_uri"] = use.uri
                item["attachment_illustration"] = str(use.path)
                break
        return result


class AttachmentImage(Illustration, Autoimage):
    pass


class AttachmentFigure(Illustration, Autofigure):
    pass


class AttachmentList(SphinxDirective):
    def run(self):
        current(self.env).has_list = True
        return [nodes.container(attachment_list=True)]


def collect_names(app, doctree):
    """Save destinations chosen by Sphinx before hidden references disappear."""
    names = {
        node["attachment_path"]: node["filename"]
        for node in doctree.findall(addnodes.download_reference)
        if "attachment_path" in node and "filename" in node
    }
    for use in registry(app.env).get(app.env.docname, Document()).uses:
        use.filename = names.get(str(use.path), "")
        if use.illustration and not use.filename:
            # Allocate an identical Sphinx destination without registering
            # image-only uses as downloads in HTML or SingleHTML.
            relative, _ = app.env.relfn2path(use.uri)
            destination = type(app.env.dlfiles)().add_file(app.env.docname, relative)
            use.filename = Path(destination).as_posix()


def entries(env, *, images=False, documents=None):
    selected = {}
    for doc in sorted(registry(env)):
        if documents is not None and doc not in documents:
            continue
        for use in registry(env)[doc].uses:
            if use.illustration and not images:
                continue
            old = selected.get(use.path)
            if old is None or (old.illustration and not use.illustration) or (use.title and not old.title):
                selected[use.path] = use
    return sorted(selected.values(), key=lambda use: (use.title or use.path.name).casefold())


def table_row(*values):
    row = nodes.row()
    for value in values:
        row += nodes.entry("", nodes.paragraph("", value))
    return row


def pdf_table(files, headers, targets, *, tex=False):
    table = nodes.table(classes=["attachment-list", "colwidths-given"])
    group = nodes.tgroup(cols=3)
    table += group
    for width in (12, 44, 44):
        group += nodes.colspec(colwidth=width)
    group += nodes.thead("", table_row(*headers))
    body = nodes.tbody()
    group += body
    for number, use in enumerate(files, 1):
        row = table_row(f"A{number}", use.title or "—", use.path.name)
        if targets:
            anchor = targets[use.path][1]
            if tex:
                row[0][0].insert(0, nodes.raw("", rf"\hypertarget{{{anchor}}}{{}}", format="latex"))
            else:
                row["ids"].append(anchor)
        body += row
    return table


def pdf_index(doctree, placeholders, files, headers, *, tex):
    """Only provide destinations for explicitly placed, nonempty tables."""
    if not files or not placeholders:
        for placeholder in placeholders:
            placeholder.replace_self([])
        return {}

    used_ids = {name for element in doctree.findall(nodes.Element) for name in element["ids"]}
    targets = {}
    for number, use in enumerate(files, 1):
        anchor = f"sphinx-attachment-{number}"
        while anchor in used_ids:
            anchor += "-a"
        targets[use.path] = (number, anchor)

    for index, placeholder in enumerate(placeholders):
        placeholder.replace_self(pdf_table(files, headers, targets if index == 0 else {}, tex=tex))
    return targets


def render_pdf(app, doctree, placeholders, files):
    """Embedding is independent of whether the author requested an index."""
    tex = app.builder.name == "latex"
    if tex and files and not latex.embed(app, doctree, files):
        files = []
    language = (app.config.language or "en").lower().replace("_", "-").split("-")[0]
    if language == "de":
        label, headers = "Anlage", ("Nr.", "Bezeichnung", "Dateiname")
    else:
        label, headers = "Attachment", ("No.", "Description", "Filename")
    targets = pdf_index(doctree, placeholders, files, headers, tex=tex)

    def reference(path, text):
        if path not in targets:
            return [nodes.Text(text)]
        number, anchor = targets[path]
        if tex:
            marker = nodes.raw("", rf"\hyperlink{{{anchor}}}{{[{label}~{number}]}}", format="latex")
            return [nodes.Text(text + " "), marker]
        marker = nodes.reference(
            "", f"[{label}\u00a0{number}]", internal=True, refid=anchor, classes=["attachment-ref"]
        )
        return [nodes.Text(text + " "), marker]

    for node in list(doctree.findall(addnodes.download_reference)):
        if "attachment_path" in node:
            node.replace_self(reference(Path(node["attachment_path"]), node.astext()))

    add_image_references(doctree, reference)


def add_image_references(doctree, reference):
    # Append outside the figure or target wrapper to preserve captions and
    # the original image link. Inline substitutions cannot contain paragraphs.
    for node in list(doctree.findall(nodes.Element)):
        if "attachment_illustration" not in node:
            continue
        path = Path(node["attachment_illustration"])
        parent = node.parent
        index = parent.index(node) + 1
        if isinstance(parent, nodes.TextElement):
            parent.insert(index, nodes.inline("", "", nodes.Text(" "), *reference(path, path.name)))
        else:
            parent.insert(index, nodes.paragraph("", "", *reference(path, path.name)))


def render(app, doctree, docname):
    if app.builder.name in {"simplepdf", "latex"} and not app.config.attachments_embed_pdf:
        files = []
    elif app.builder.name == "simplepdf":
        files = entries(app.env, images=app.config.attachments_embed_images)
    elif app.builder.name == "latex":
        # A project may build several manuals. Select only references still
        # present after toctree assembly, including hidden registrations.
        paths = {
            Path(node[key])
            for node in doctree.findall(nodes.Element)
            for key in ("attachment_path", "attachment_illustration")
            if key in node
        }
        files = [
            use
            for use in entries(app.env, images=app.config.attachments_embed_images, documents=app.builder.docnames)
            if use.path in paths
        ]
    for para in list(doctree.findall(nodes.paragraph)):
        if para.get("attachment_hidden"):
            para.replace_self([])
    placeholders = [node for node in doctree.findall(nodes.container) if node.get("attachment_list")]
    if app.builder.name in {"simplepdf", "latex"}:
        render_pdf(app, doctree, placeholders, files)
        return
    if app.builder.name == "qthelp":
        files = {use.path: use for use in entries(app.env, images=True)}

        def reference(path, text):
            return [qthelp.link(app.config, files[path], text)]

        for node in list(doctree.findall(addnodes.download_reference)):
            if "attachment_path" in node:
                node.replace_self(reference(Path(node["attachment_path"]), node.astext()))
        add_image_references(doctree, reference)
    for placeholder in placeholders:
        listing = nodes.bullet_list(classes=["attachment-list"])
        for use in entries(app.env, images=app.builder.name == "qthelp"):
            if app.builder.name == "qthelp":
                link = qthelp.link(app.config, use, use.title or use.path.name)
            else:
                link = download(use, collected=True)
            para = nodes.paragraph("", "", link)
            if use.title and use.title != use.path.name:
                para += nodes.Text(f" ({use.path.name})")
            listing += nodes.list_item("", para)
        placeholder.replace_self([listing] if len(listing) else [])
    if app.builder.format != "html":
        for node in list(doctree.findall(addnodes.download_reference)):
            if node.get("attachment"):
                node.replace_self(node.children)


def publish_qthelp(app, exception):
    if exception is None and app.builder.name == "qthelp":
        qthelp.publish(app, entries(app.env, images=True))


def embed(app, pagename, templatename, context, doctree):
    if app.builder.name != "simplepdf" or not app.config.attachments_embed_pdf or pagename != app.config.root_doc:
        return
    # The source exists even when the builder defers copying downloads.
    links = [context.get("metatags", "")]
    for use in entries(app.env, images=app.config.attachments_embed_images):
        title = escape(use.title or use.path.name, quote=True)
        links.append(f'<link rel="attachment" href="{escape(use.path.as_uri())}" title="{title}">')
    context["metatags"] = "\n".join(links)


def purge(app, env, docname):
    registry(env).pop(docname, None)


def merge(app, env, docnames, other):
    incoming = registry(other)
    registry(env).update({name: incoming[name] for name in docnames if name in incoming})


def refresh_lists(app, env):
    return [name for name, doc in registry(env).items() if doc.has_list]


def setup(app):
    app.setup_extension("sphinx_autoimage")
    app.add_config_value("attachments_sources", [], "env", types=[list, tuple])
    app.add_config_value("attachments_embed_pdf", True, "html", types=[bool])
    app.add_config_value("attachments_embed_images", True, "html", types=[bool])
    app.add_config_value("attachments_qthelp_dir", "_static/attachments", "html", types=[str])
    app.add_config_value("attachments_qthelp_prefix", "qthelp://", "html", types=[str])
    app.connect("builder-inited", qthelp.validate)
    app.connect("build-finished", publish_qthelp, priority=400)
    app.add_role("attachment", AttachmentRole())
    app.add_directive("attachment", Attachment)
    app.add_directive("attachment-image", AttachmentImage)
    app.add_directive("attachment-figure", AttachmentFigure)
    app.add_directive("attachment-code", AttachmentCode)
    app.add_directive("attachment-list", AttachmentList)
    app.connect("env-purge-doc", purge)
    app.connect("env-merge-info", merge)
    app.connect("env-updated", refresh_lists)
    app.connect("doctree-read", collect_names, priority=900)
    app.connect("doctree-resolved", render)
    app.connect("html-page-context", embed)
    return {
        "version": version("sphinx-attachments"),
        "env_version": 3,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
