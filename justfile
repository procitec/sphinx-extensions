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
    uv run --no-sync ruff check packages tools docs

# Apply safe lint fixes and format. The final lint pass reports unresolved issues.
fix: sync
    uv run --no-sync ruff check --fix-only --no-unsafe-fixes packages tools docs
    uv run --no-sync ruff format packages tools docs
    uv run --no-sync ruff check packages tools docs

# Format Python files in place.
format: sync
    uv run --no-sync ruff format packages tools docs

# Report formatting differences without changing files.
format-check: sync
    uv run --no-sync ruff format --check packages tools docs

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
check: lint format-check test docs build

# Update the Sphinx resolution in uv.lock without editing package metadata.
update-sphinx: policy
    uv lock --upgrade-package sphinx
