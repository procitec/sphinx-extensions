# Show available recipes.
default:
    @just --list

# Compare member requirements with the workspace Sphinx policy.
policy:
    uv run --no-project tools/check_sphinx.py

# Install all workspace members and development groups from uv.lock.
sync: policy
    uv sync --locked --all-packages --all-groups
    uv pip check

# Build one wheel per workspace member in dist/.
build:
    uv build --all-packages --wheel

# Run the workspace and package test suites in separate pytest processes.
test: sync
    uv run --no-sync python tools/test_all.py

# Check Python code against the shared Ruff rules.
lint: sync
    uv run --no-sync ruff check packages tools docs testing

# Apply safe lint fixes and format. The final lint pass reports unresolved issues.
fix: sync
    uv run --no-sync ruff check --fix-only --no-unsafe-fixes packages tools docs testing
    uv run --no-sync ruff format packages tools docs testing
    uv run --no-sync ruff check packages tools docs testing

# Format Python files in place.
format: sync
    uv run --no-sync ruff format packages tools docs testing

# Report formatting differences without changing files.
format-check: sync
    uv run --no-sync ruff format --check packages tools docs testing

# Build all HTML guides and validate local links in build/site/.
docs: sync
    uv run --no-sync python tools/build_docs.py

# Test freshly built wheels against all supported Sphinx targets.
matrix python="3.14":
    uv run --no-project --python {{quote(python)}} python tools/matrix.py

# Test a single Sphinx target, e.g. just matrix-one 8.1.3.
matrix-one target python="3.14":
    uv run --no-project --python {{quote(python)}} python tools/matrix.py --target {{quote(target)}}

# Run all local checks and build the wheels. Stop on the first failure.
check: check-generation lint format-check test docs build

# Update the Sphinx resolution in uv.lock without editing package metadata.
update-sphinx: policy
    uv lock --upgrade-package sphinx

test-unit: sync
    uv run --no-sync python tools/test_all.py --kind unit

test-integration: sync
    uv run --no-sync python tools/test_all.py --kind integration

test-cli: sync
    uv run --no-sync python tools/test_all.py --kind cli

test-package package: sync
    uv run --no-sync python tools/test_all.py --package {{quote(package)}}

test-combined: sync
    uv run --no-sync python tools/test_all.py --package combined

test-parallel: sync
    uv run --no-sync python tools/test_all.py --parallel

coverage: sync
    uv run --no-sync python tools/test_all.py --coverage

test-packaging:
    uv run --no-project python tools/test_wheels.py

# Display the workspace generation and individual versions.
versions:
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --versions

# Compare with the last first-parent release or an explicit tag.
check-generation base="":
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --base {{quote(base)}}

# Validate a release without creating a tag.
check-tag tag:
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --tag {{quote(tag)}}

# Explicit version changes only. No commit, tag or publication.
bump-generation:
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --generation

bump-minor package:
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --minor {{quote(package)}}

bump-patch package:
    uv run --no-project --with packaging==26.4 python tools/check_release_tag.py --patch {{quote(package)}}
