# Run `just` to list the recipes.

default:
    @just --list

# Install dependencies and the git hook that scans commits for secrets
setup:
    uv sync
    pre-commit install

# Lint
lint:
    uv run ruff check .

# Check formatting without changing files
format-check:
    uv run ruff format --check .

# Format files in place
format:
    uv run ruff format .

# Everything CI runs
check:
    uv sync --locked
    just lint
    just format-check
