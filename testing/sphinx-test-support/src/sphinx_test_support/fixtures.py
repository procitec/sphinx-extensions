"""Small project factory shared by the workspace's Sphinx tests."""

import json
import re
import shutil
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from textwrap import dedent

import pytest
from bs4 import BeautifulSoup
from sphinx.testing.util import SphinxTestApp


def check_diagnostics(output, *, expect_errors=(), expect_warnings=(), expect_diagnostics=()):
    output = re.sub(r"\x1b\[[0-9;]*m", "", output).strip()
    messages = re.split(r"(?m)\n(?=[^\n]*?\b(?:WARNING|ERROR|CRITICAL):)", output) if output else []
    for level, patterns in (("ERROR", expect_errors), ("WARNING", expect_warnings), (None, expect_diagnostics)):
        for pattern in patterns:
            for i, message in enumerate(messages):
                severity = re.search(r"\b(WARNING|ERROR|CRITICAL):", message)
                if (level is None or (severity and severity[1] == level)) and re.search(pattern, message):
                    messages.pop(i)
                    break
            else:
                raise AssertionError(f"Missing {level or 'diagnostic'} /{pattern}/ in\n{output}")
    if messages:
        raise AssertionError("Unexpected Sphinx diagnostics\n" + "\n".join(messages))


@dataclass
class SphinxBuildResult:
    app: SphinxTestApp
    warnings: str
    status: str
    statuscode: int

    @property
    def srcdir(self):
        return Path(self.app.srcdir)

    @property
    def outdir(self):
        return Path(self.app.outdir)

    def path(self, name):
        return self.outdir / name

    def read_text(self, name):
        return self.path(name).read_text(encoding="utf-8")

    def read_json(self, name):
        return json.loads(self.read_text(name))

    def read_html(self, name="index.html"):
        return BeautifulSoup(self.read_text(name), "html.parser")

    @property
    def html(self):
        return self.read_text("index.html")

    @property
    def text(self):
        return " ".join(self.read_html().get_text(" ", strip=True).split())

    def select(self, selector, name="index.html"):
        return self.read_html(name).select(selector)

    def one(self, selector, name="index.html"):
        matches = self.select(selector, name)
        assert len(matches) == 1, f"Expected one {selector!r} in {name}, found {len(matches)}"
        return matches[0]

    def doctree(self, name="index"):
        return self.app.env.get_doctree(name)


class SphinxProject:
    def __init__(self, srcdir, make_app, builder, config, parallel):
        self.srcdir = srcdir
        self.make_app = make_app
        self.builder = builder
        self.config = config
        self.parallel = parallel
        self.warning = StringIO()
        self.status = StringIO()
        self.app = None

    def write_file(self, name, content):
        path = self.srcdir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def build(self, *, force_all=False, **expectations):
        if self.app is None:
            self.app = self.make_app(
                srcdir=self.srcdir,
                buildername=self.builder,
                confoverrides=self.config,
                warning=self.warning,
                status=self.status,
                parallel=self.parallel,
            )
        self.app.build(force_all=force_all)
        result = SphinxBuildResult(self.app, self.warning.getvalue(), self.status.getvalue(), self.app.statuscode)
        for stream in (self.warning, self.status):
            stream.seek(0)
            stream.truncate()
        check_diagnostics(result.warnings, **expectations)
        assert result.statuscode == 0, result.status
        return result


@pytest.fixture
def sphinx_project(make_app, tmp_path, request):
    def create(root=None, *, srcdir=None, rst=None, extensions=(), config=None, builder="html", parallel=0):
        dest = tmp_path / f"project-{len(list(tmp_path.glob('project-*')))}"
        if root:
            srcdir = request.path.parents[1] / "roots" / f"test-{root}"
        if srcdir:
            shutil.copytree(srcdir, dest, ignore=shutil.ignore_patterns("_build", "__pycache__"))
        else:
            dest.mkdir()
        project = SphinxProject(dest, make_app, builder, config or {}, parallel)
        if extensions or not (dest / "conf.py").exists():
            project.write_file("conf.py", f"extensions = {list(extensions)!r}\n")
        if rst is not None:
            project.write_file("index.rst", dedent(rst))
        return project

    return create


@pytest.fixture
def sphinx_build(sphinx_project):
    def build(*args, expect_errors=(), expect_warnings=(), expect_diagnostics=(), **kwargs):
        return sphinx_project(*args, **kwargs).build(
            expect_errors=expect_errors, expect_warnings=expect_warnings, expect_diagnostics=expect_diagnostics
        )

    return build
