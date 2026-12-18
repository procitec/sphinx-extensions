"""Build the overview and each member guide into a fresh static site."""

import os
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from theme_demos import build_previews

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "build/site"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src"} and value:
                self.urls.append(value)
            if key == "id":
                self.ids.add(value)


def validate(site, previews):
    pages = {}
    for page in site.rglob("*.html"):
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        pages[page.resolve()] = parser
    errors = []
    for page, data in pages.items():
        options = previews.get(page.parent, {})
        assets = ["procitec.css", "typography.css", "procitec-light.css"]
        if options.get("color_scheme", "auto") != "light":
            assets.append("procitec-dark.css")
        if not options.get("nosidebar"):
            assets.append("go2signals.svg" if options.get("brand") == "go2signals" else "procitec-full.png")
        for asset in assets:
            if not any(urlsplit(url).path.endswith("_static/" + asset) for url in data.urls):
                errors.append(f"{page.relative_to(site)} missing theme resource {asset}")
        for url in data.urls:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                continue
            path = (page.parent / unquote(parts.path)).resolve() if parts.path else page
            if not path.is_file() or (
                parts.fragment and path in pages and unquote(parts.fragment) not in pages[path].ids
            ):
                errors.append(f"{page.relative_to(site)} -> {url}")
    for css in site.rglob("_static/typography.css"):
        fonts = css.parent / "fonts"
        for subset in ("latin", "latin-ext"):
            for style in ("normal", "italic"):
                font = fonts / f"inter-{subset}-wght-{style}.woff2"
                if not font.is_file() or not font.stat().st_size:
                    errors.append(f"Missing font {font.relative_to(site)}")
    if errors:
        raise SystemExit("Site validation failed\n" + "\n".join(errors))
    print(f"Checked local links across {len(pages)} pages")


def main():
    SITE.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SITE.parent) as tmp:
        base = Path(tmp)
        sources = [
            ROOT / "docs",
            *(p.parent / "docs" for p in sorted(ROOT.glob("packages/*/pyproject.toml"))),
        ]
        for src in sources:
            name = src.parent.name if src.parent != ROOT else ""
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "sphinx",
                    "-q",
                    "-W",
                    "-E",
                    "-b",
                    "html",
                    "-d",
                    base / "cache" / (name or "overview"),
                    src,
                    base / "site" / name,
                ],
                check=True,
                env={**os.environ, "SPHINX_WORKSPACE_SITE": "1"},
            )
        previews = build_previews(base)
        validate(base / "site", previews)
        if SITE.exists():
            shutil.rmtree(SITE)
        (base / "site").rename(SITE)
    print(SITE / "index.html")


if __name__ == "__main__":
    main()
