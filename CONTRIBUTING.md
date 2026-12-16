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

The documentation workflow checks pull requests. Pushes and manual runs on
`main` deploy the combined site. Select **GitHub Actions** as the source
under **Settings → Pages** once. If the repository moves, update the URLs
in the READMEs, package metadata and guides together.

## Releases

All seven distributions start at `26.4`. The first component is the two-digit
year and the second identifies the shared release series within that year.
Omit the patch component for the initial release of a series.

- For a package-specific change, increment only that package's patch level.
  For example, `sphinx-autoimage` can move to `26.4.1` and then `26.4.2`
  while `sphinx-rst-table` stays at `26.4` or moves independently to `26.4.1`.
- For a shared change such as a new Python range or Sphinx policy, move
  all seven packages to the next series, e.g. `26.5` or `27.1` in the next year.
  Start each package without a patch suffix again.
- The virtual root and the internal test helper are outside this scheme.

### Tagging a release

| Tag | Required version in package metadata |
| --- | --- |
| `v26.4` | All seven distributions must declare exactly `26.4`. |
| `v26.4.1-sphinx-gherkinfile` | Only `sphinx-gherkinfile` must declare exactly `26.4.1`. |
| `v26.4.1-gherkin-lint` | Only `gherkin-lint` must declare exactly `26.4.1`. |

Use the distribution name from `[project].name`. Patch numbers start at 1.
The tag describes the change. Every release contains all seven wheels from the
tagged commit, each with its own version. No PyPI upload runs.

For a patch, edit the affected package's `pyproject.toml` first. For example,
after changing `sphinx-gherkinfile` to `26.4.1`, run the following from the root.

```sh
uv lock
just check-tag v26.4.1-sphinx-gherkinfile
just check
git add packages/sphinx-gherkinfile uv.lock
git diff --cached
git commit -m "Fix feature file handling"
git push
```

Once the release commit is on the intended branch, tag that commit. If you
use pull requests, check out the merged commit before tagging.

```sh
git tag -a v26.4.1-sphinx-gherkinfile -m "Fix feature file handling"
git push origin v26.4.1-sphinx-gherkinfile
```

For the first shared release, check the committed baseline with
`just check-tag v26.4`, then use `git tag -a v26.4 -m "Shared release 26.4"`
and `git push origin v26.4`.

The local check reads the working tree and makes no changes. GitHub Actions
checks the tagged commit before building. Only pushes of tags matching
`v*` start the release workflow path. A malformed tag, unknown distribution
or version mismatch fails verification. Branch pushes, pull requests and
manual runs cannot publish releases. After Linux and Windows verification
and the Sphinx matrix pass, GitHub attaches the tested wheels individually.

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
