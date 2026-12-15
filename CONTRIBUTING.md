# Contributor guide

Run commands from the repository root with uv. CI covers CPython 3.13 and
3.14 on Linux and Windows. The local default remains Python 3.13. To use
Python 3.14 for the locked environment, set `UV_PYTHON=3.14` before running
`just check`. The root is a virtual project.
Keep one lockfile and one shared development environment for all packages.

## Development

```sh
uv run --no-project tools/check_sphinx.py
uv sync --locked --all-packages --all-groups
uv pip check
uv run --no-sync python tools/test_all.py
uv build --all-packages --wheel
```

The preflight checks direct Sphinx requirements without editing files.
Each extension can declare its own minimum within the workspace policy.
The standalone linter is excluded from that check. The test runner launches
one pytest process per package. Run `uv lock --upgrade-package sphinx`
to refresh the lock, inspect the diff and repeat verification.

## Code quality

The root `pyproject.toml` defines the Ruff rules and the 120-column formatting
target. All members inherit the Python 3.13 target from the root.
The test specification package allows the three punctuation characters
used for smart quotes and the N/A label. Both lint and formatting checks
are required in CI.

* `just lint` and `just format-check` report problems without editing sources.
* `just format` formats Python files in place.
* `just fix` applies safe fixes, formats and checks the result.
* `just check` checks style, runs the locked tests and builds documentation and wheels.

## Compatibility

Use `just matrix` for Python 3.14 or `just matrix 3.13` to select an interpreter.
Use `just matrix-one 8.1.3 3.13` for a single combination. The equivalent
uv commands for the default matrix interpreter are below.

```sh
uv run --no-project --python 3.14 python tools/matrix.py
uv run --no-project --python 3.14 python tools/matrix.py --target 8.1.3
```

The matrix builds six wheels once. It checks the newest stable interpreter-compatible
release of each configured Sphinx series and the fixed SingleHTML baseline.
Each target gets a fresh environment outside the source tree. Use
`--dist DIR` to test an existing directory with one wheel per package.
The check leaves the development environment and lock unchanged.

## Documentation

```sh
uv run --no-sync python tools/build_docs.py
```

Open `build/site/index.html`. The overview lives in `docs/`. Each member
owns its own `docs/` with a Sphinx configuration and a guide. The extension
guides render the same example files they display as source. Warnings fail
the build. The site directory is replaced only after all guides build.

The documentation workflow checks pull requests. Pushes and manual runs on
`main` deploy the combined site. Select **GitHub Actions** as the source
under **Settings → Pages** once. If the repository moves, update the URLs
in the READMEs, package metadata and guides together.

## Releases

Bump the versions of changed packages before publishing, run `uv lock`
and commit reviewed changes. Push a unique tag matching `extensions-*`.
The CI workflow tests Linux and Windows before publishing the six wheels
as individual GitHub Release assets. Package versions are independent.
A release tag identifies the workspace snapshot. No PyPI upload runs.

## Typography

All guides use Alabaster with the shared stylesheet in `docs/_static/typography.css`.
Change `--docs-sans` and `--docs-mono` there to adjust the typefaces.
Sphinx copies the fonts into each guide so the HTML works offline.
The font files come from [@fontsource-variable/inter](https://www.npmjs.com/package/@fontsource-variable/inter/v/5.3.2)
and include the Latin and Latin Extended subsets in upright and italic styles.
Keep [Inter's license](docs/_static/fonts/Inter-LICENSE.txt) with the fonts.
