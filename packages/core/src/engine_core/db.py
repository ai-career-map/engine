"""Database connection and the plain SQL migration runner."""

import os
from importlib import resources

import psycopg

DATABASE_URL_ENV = "DATABASE_URL"

_CREATE_SCHEMA_MIGRATIONS = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version text PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now()
)
"""


class DatabaseUrlMissing(RuntimeError):
    """Raised when DATABASE_URL is not set."""


def database_url() -> str:
    """Return the connection string from DATABASE_URL, or raise DatabaseUrlMissing."""
    url = os.environ.get(DATABASE_URL_ENV, "").strip()
    if not url:
        raise DatabaseUrlMissing(f"{DATABASE_URL_ENV} is not set")
    return url


def connect(url: str | None = None) -> psycopg.Connection:
    """Open a connection to `url`, or to DATABASE_URL when `url` is None."""
    return psycopg.connect(url if url is not None else database_url())


def available_migrations() -> list[tuple[str, str]]:
    """Return (version, sql) for each packaged migration, in filename order."""
    folder = resources.files("engine_core").joinpath("migrations")
    files = sorted(
        (entry for entry in folder.iterdir() if entry.name.endswith(".sql")),
        key=lambda entry: entry.name,
    )
    return [(entry.name.removesuffix(".sql"), entry.read_text(encoding="utf-8")) for entry in files]


def migrate(conn: psycopg.Connection) -> list[str]:
    """Apply the migrations not yet recorded in schema_migrations.

    Each migration runs in its own transaction together with its row in
    schema_migrations. Returns the versions applied, in order; an empty list
    means the database was already up to date.
    """
    if conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError("migrate needs a connection with no open transaction")
    with conn.transaction():
        conn.execute(_CREATE_SCHEMA_MIGRATIONS)
        applied = {row[0] for row in conn.execute("SELECT version FROM schema_migrations")}
    done: list[str] = []
    for version, sql in available_migrations():
        if version in applied:
            continue
        with conn.transaction():
            conn.execute(sql)
            conn.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (version,))
        done.append(version)
    return done
