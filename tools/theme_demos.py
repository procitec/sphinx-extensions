"""Build the Pages previews from independent Sphinx configurations."""

import json
import os
import subprocess
import sys
from pathlib import Path

THEME = "sphinx-procitec-theme"
SOURCE = Path(__file__).resolve().parents[1] / "packages" / THEME / "demos"

# Each group shares one RST source. The first variant is its landing page.
GROUPS = {
    "brands": {
        "procitec": ("PROCITEC", {"brand": "procitec"}),
        "go2signals": ("go2signals", {"brand": "go2signals"}),
    },
    "headings": {
        "plain": ("Default", {}),
        "underline": ("Underline", {"heading_style": "underline"}),
        "levels": ("Custom levels", {"red_headings": [1, 2], "underline_headings": [1, 2, 3]}),
        "uppercase": ("Uppercase", {"uppercase_headings": True}),
        "markers": ("Red markers", {"red_list_markers": True}),
        "combined": (
            "Combined",
            {
                "red_headings": [1, 2],
                "underline_headings": [1, 2, 3],
                "uppercase_headings": True,
                "red_list_markers": True,
            },
        ),
    },
    "tables": {
        "marp": ("Marp · default", {"table_striping": "marp"}),
        "subtle": ("Subtle", {"table_striping": "subtle"}),
        "off": ("No stripes", {"table_striping": "off"}),
    },
    "layout": {
        "standard": ("Default", {}),
        "wide": ("Full width", {"body_max_width": None, "text_max_width": None, "sidebarwidth": 300}),
        "compact": (
            "Compact sidebar",
            {"sidebarwidth": 210, "show_search": False, "show_version": False, "sticky_sidebar": False},
        ),
        "focus": ("Reading mode", {"nosidebar": True, "show_breadcrumbs": False, "show_navigation": False}),
    },
}


SCHEMES = ("auto", "light", "dark")


def directory(key, scheme):
    return key if scheme == "auto" else f"{key}-{scheme}"


def previews():
    for group, variants in GROUPS.items():
        for key, (label, options) in variants.items():
            for scheme in SCHEMES:
                yield group, directory(key, scheme), label, {**options, "color_scheme": scheme}


def build_previews(base):
    destinations = {}
    for group, key, label, options in previews():
        target = base / "site" / THEME / "demos" / key
        scheme = options["color_scheme"]
        variant = key.removesuffix(f"-{scheme}")
        context = {
            "schemes": {mode: directory(variant, mode) for mode in SCHEMES},
            "group": group,
            "key": key,
            "label": label,
            "options": options,
            "groups": {name: directory(next(iter(items)), scheme) for name, items in GROUPS.items()},
            "variants": {directory(slug, scheme): title for slug, (title, _) in GROUPS[group].items()},
        }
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
                base / "cache" / "demos" / key,
                SOURCE,
                target,
            ],
            check=True,
            env={**os.environ, "PROCITEC_THEME_DEMO": json.dumps(context)},
        )
        destinations[target.resolve()] = options
    return destinations
