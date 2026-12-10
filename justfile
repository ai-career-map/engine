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

# Start the local Postgres and wait until it is healthy
db-up:
    docker compose -f infra/compose.yaml up -d --wait

# Stop the local Postgres (the data volume is kept)
db-down:
    docker compose -f infra/compose.yaml down

# Run the tests (needs DATABASE_URL, see the README)
test:
    uv run pytest

# Everything CI runs
check:
    uv sync --locked
    just lint
    just format-check
    just test
