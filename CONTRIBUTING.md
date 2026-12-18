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

## Testing

Run these recipes at the workspace root. Each suite has a separate pytest
process so that Sphinx and Docutils registrations do not leak across packages.

| Command | Scope |
| --- | --- |
| `just test` | All member, policy, fixture and combined tests with the locked dependencies |
| `just test-unit` | Python logic and policy checks |
| `just test-integration` | Sphinx builds, linter samples and combined tests |
| `just test-cli` | Installed entry points and the Sphinx command line |
| `just test-package sphinx-autoimage` | One package, selected by distribution name |
| `just test-combined` | All five extensions in one project |
| `just test-parallel` | Two pytest workers per package, with the combined suite running separately |
| `just test-packaging` | Build fresh wheels and check each in a separate runtime environment |
| `just coverage` | Branch and line coverage of production code, including CLI subprocesses |

Read the HTML report at `build/coverage/html/index.html` or use
`build/coverage/coverage.xml`. CI uploads both. No minimum percentage is enforced.
The packaging checks also run against CI's actual release artifacts.
The linter must work without Sphinx. The feature extension must pull in the
local linter through its own runtime requirements.

### Writing tests

Keep tests next to their package under `tests/unit`, `tests/integration` or
`tests/cli`. Add directories only when needed. Put reusable Sphinx inputs in
`tests/roots/test-NAME`, including a minimal `conf.py` and `index.rst`.
Use the workspace's development environment. The internal helper under
`testing/sphinx-test-support` is a development dependency outside the release
members. Each extension loads `sphinx.testing.fixtures` and
`sphinx_test_support.fixtures` in its test conftest.

For a new integration test use a copied root or an inline example.

```python
def test_feature(sphinx_build):
    result = sphinx_build("autofeature")
    assert "Parameter module changed" in result.text
    assert result.select("table")


def test_missing_label(sphinx_build):
    sphinx_build(rst=":ref:`undefined-label`", expect_warnings=["undefined-label"])
```

By default any Sphinx diagnostic or unsuccessful status fails the test.
Each regular expression in `expect_warnings` or `expect_errors` consumes one
message. Use `expect_diagnostics` only when supported releases differ in
severity. Assert exceptions separately with `pytest.raises`. Prefer DOM
selectors (`one` requires exactly one match), doctrees or parsed JSON over
HTML formatting. Cross-case action references are supported. Verify the
link target and displayed action number.

Use `sphinx_project` to modify files between calls to `project.build()`.
These reuse the same environment. Read the first output before rebuilding
because both results point to the same files. The combined suite checks
HTML, SingleHTML and Sphinx's own parallel reading and domain merging on
platforms where parallel builds are available. This last test is separate
from pytest worker concurrency.

## Compatibility

Use `just matrix` for Python 3.14 or `just matrix 3.13` to select an interpreter.
Use `just matrix-one 8.1.3 3.13` for a single combination. The equivalent
uv commands for the default matrix interpreter are below.

```sh
uv run --no-project --python 3.14 python tools/matrix.py
uv run --no-project --python 3.14 python tools/matrix.py --target 8.1.3
```

The matrix builds seven wheels once. It checks the newest stable interpreter-compatible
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

Run `just docs` and follow **theme demos** on the overview to compare
the theme variants locally. Each variant builds in auto, light and dark mode. The switch uses static
links and preserves the selected example.
To add one, choose a unique directory name, a label and theme options
in `GROUPS` in `tools/theme_demos.py`. The first entry opens by default.
Variants in a group share the same sample from
`packages/sphinx-procitec-theme/demos/<group>.inc`. The navigation and
**Show conf.py** snippet are generated from the same settings.

The documentation workflow checks pull requests. Pushes and manual runs on
`main` deploy the combined site. Select **GitHub Actions** as the source
under **Settings → Pages** once. If the repository moves, update the URLs
in the READMEs, package metadata and guides together.

## Releases

The root and all seven distributions start at `27.0.0`.
Use `GENERATION.FEATURE.PATCH`. The virtual root stays at `G.0.0`.
Packages share the generation and can independently add compatible features
or fixes. This includes gherkin-lint, which has no Sphinx dependency.
The internal test helper is outside the scheme.

The root Python and Sphinx ranges define compatibility. Removing support for
any previously supported version requires a new generation. Extending a
range is compatible. For incompatible changes to directives, roles, data
formats or CLI behavior, start a new generation manually. The check cannot
infer these changes from source code. Review package-specific dependencies
separately.

| Command | Effect |
| --- | --- |
| `just versions` | Show the root and all package versions. |
| `just check-generation` | Compare the working tree with the last release. |
| `just check-generation v27.0.0` | Compare against a specific baseline. |
| `just check-tag v27.0.0` | Check the initial release before tagging. |
| `just bump-patch sphinx-autoimage` | Increase its patch number only. |
| `just bump-minor sphinx-autoimage` | Increase its feature number and reset its patch. |
| `just bump-generation` | Advance the root and every package to the next G.0.0. |

Only explicit bump commands edit version fields. They update uv.lock and
restore the original files if locking fails. Review the diff before committing.
The checks, sync, builds and CI never increment versions.

### Git and CI

Use a full clone with current tags. The first generation starts at
`v27.0.0`. Earlier calendar releases are ignored. A generation tag requires
every package to have the exact root version. A package tag uses its normalized
distribution name, for example `v27.1.0-sphinx-autoimage` or
`v27.0.1-gherkin-lint`. All wheels are attached to each GitHub release.
There is no PyPI upload.

The check walks the first-parent history from HEAD. It accepts both annotated
and lightweight release tags and skips the candidate commit during a tag
build. Merged maintenance tags on other lines do not change the baseline.
Keep failed tags cleaned up or moved, and refresh local tags after moving
them. A shallow checkout fails the automatic check. An extracted source
archive has no history, so only the current metadata can be checked.
Use `just check-generation TAG` to select an existing reference explicitly.

Run `just check` and `just check-tag TAG` before tagging the reviewed commit.
For example, after a compatible change and a manual version update:

```sh
just check-tag v27.1.0-sphinx-autoimage
git tag -a v27.1.0-sphinx-autoimage -m "Add image options"
git push origin v27.1.0-sphinx-autoimage
```

GitHub Actions fetches full history and validates release tags on pushes
matching `v*`. Only tagged releases can publish wheels after verification
on Linux and Windows and the Sphinx matrix.

## Theme licensing

The proprietary [theme license](packages/sphinx-procitec-theme/LICENSE)
applies to the entire theme package except third-party materials.
Only PROCITEC GmbH and employees acting on its behalf may run builds
using the theme. The public guides can be read by everyone.

## Typography

All guides use the PROCITEC theme based on Alabaster with the shared stylesheet in `packages/sphinx-procitec-theme/src/sphinx_procitec_theme/theme/static/typography.css`.
Change `--docs-sans` and `--docs-mono` there to adjust the typefaces.
Sphinx copies the fonts into each guide so the HTML works offline.
The font files come from [@fontsource-variable/inter](https://www.npmjs.com/package/@fontsource-variable/inter/v/5.3.2)
and include the Latin and Latin Extended subsets in upright and italic styles.
Keep [Inter's license](packages/sphinx-procitec-theme/src/sphinx_procitec_theme/theme/static/fonts/Inter-LICENSE.txt) with the fonts.
