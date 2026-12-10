"""Shared pytest fixtures."""

import os
import secrets

import psycopg
import pytest
from engine_core import db as engine_db
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo


@pytest.fixture
def db():
    """A psycopg connection to a fresh, migrated database, dropped afterwards.

    The database is created on the server DATABASE_URL points to and is named
    engine_test_<8 random hex chars>. The connection is in autocommit mode, so a
    failed statement in a test does not leave an aborted transaction behind.
    """
    url = os.environ.get(engine_db.DATABASE_URL_ENV, "").strip()
    if not url:
        pytest.fail(
            f"{engine_db.DATABASE_URL_ENV} is not set. Start Postgres with `just db-up` and set "
            f"{engine_db.DATABASE_URL_ENV}=postgresql://engine@127.0.0.1:5432/engine",
            pytrace=False,
        )

    name = f"engine_test_{secrets.token_hex(4)}"
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    try:
        test_url = make_conninfo(**{**conninfo_to_dict(url), "dbname": name})
        with psycopg.connect(test_url, autocommit=True) as conn:
            engine_db.migrate(conn)
            yield conn
    finally:
        with psycopg.connect(url, autocommit=True) as admin:
            admin.execute(
                sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name))
            )
