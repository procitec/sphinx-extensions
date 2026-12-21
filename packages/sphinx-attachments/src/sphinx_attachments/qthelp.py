"""Publish original files as Qt Help resources, independent of the link scheme."""

from __future__ import annotations

import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote, urlsplit

from docutils import nodes
from sphinx.errors import ConfigError, ExtensionError


def validate(app):
    if app.builder.name != "qthelp":
        return
    directory = app.config.attachments_qthelp_dir
    parts = directory.split("/")
    if (
        len(parts) < 2
        or parts[0] != "_static"
        or any(not part.rstrip(". ") or not re.fullmatch(r"[\w. -]+", part) for part in parts)
    ):
        raise ConfigError(
            "attachments_qthelp_dir must be a dedicated subdirectory of _static, e.g. _static/attachments"
        )
    prefix = app.config.attachments_qthelp_prefix
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9+.-]*://[^?#\s\\]*", prefix):
        raise ConfigError("attachments_qthelp_prefix must be a scheme or URL base, e.g. attachment://")
    try:
        url = urlsplit(prefix)
    except ValueError as exc:
        raise ConfigError(f"Invalid attachments_qthelp_prefix: {exc}") from exc
    if url.scheme in {"javascript", "data", "vbscript", "file"} or url.username is not None:
        raise ConfigError("attachments_qthelp_prefix must use a help or application URL without credentials")


def url_base(config):
    prefix = config.attachments_qthelp_prefix
    if not prefix.endswith("://"):
        return prefix.removesuffix("/") + "/"
    # Mirror sphinxcontrib.qthelp's normalization of the QHP namespace.
    name = config.qthelp_namespace or f"org.sphinx.{config.qthelp_basename}.{config.version}"
    name = re.sub(r"[^a-zA-Z0-9.\-]", "", name)
    namespace = re.sub(r"\.+", ".", name).strip(".").lower()
    return f"{prefix}{namespace}/doc/"


def resource(config, use):
    return f"{config.attachments_qthelp_dir}/{Path(use.filename).as_posix()}"


def link(config, use, label):
    href = url_base(config) + quote(resource(config, use))
    return nodes.reference("", label, refuri=href, classes=["attachment"])


def publish(app, files):
    """Complete the builder's manifest before a separate qhelpgenerator run."""
    output = Path(app.outdir)
    project = output / f"{app.config.qthelp_basename}.qhp"
    tree = ET.parse(project)
    listing = tree.find("./filterSection/files")
    if listing is None:
        raise ExtensionError(f"Missing Qt Help file list in {project}")
    directory = app.config.attachments_qthelp_dir + "/"
    # Rebuild our own entries. QtHelp scans old _static files on incremental
    # builds, skips JS, and includes HTML downloads from arbitrary folders.
    downloads = {f"_downloads/{Path(use.filename).as_posix()}" for use in files}
    for element in listing.findall("file"):
        name = element.text or ""
        if name in downloads or (
            name.startswith(directory) and re.fullmatch(r"[a-f0-9]{32}/[^/]+", name[len(directory) :])
        ):
            listing.remove(element)
    for use in files:
        name = resource(app.config, use)
        target = output / name
        if not target.resolve().is_relative_to(output.resolve()):
            raise ExtensionError(f"Qt Help attachment outside the output directory: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(use.path, target)
        ET.SubElement(listing, "file").text = name
    ET.indent(tree, space="    ")
    tree.write(project, encoding="utf-8", xml_declaration=True)
