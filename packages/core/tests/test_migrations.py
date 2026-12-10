import uuid
from datetime import UTC, datetime

import psycopg
import pytest
from engine_core.db import available_migrations, migrate
from psycopg.types.json import Jsonb

NOW = datetime(2026, 12, 10, tzinfo=UTC)


def insert_posting(conn, **overrides):
    row = {
        "source": "greenhouse",
        "company_slug": "acme",
        "company_name": "Acme",
        "source_id": "123",
        "title": "Engineer",
        "workplace_type": "remote",
        "url": "https://example.com/jobs/123",
        "apply_url": "https://example.com/jobs/123/apply",
        "description_text": "text",
        "blocks": Jsonb([]),
        "text_version": 1,
        "first_seen_at": NOW,
        "last_seen_at": NOW,
    }
    row.update(overrides)
    columns = ", ".join(row)
    placeholders = ", ".join(f"%({key})s" for key in row)
    return conn.execute(
        f"INSERT INTO postings ({columns}) VALUES ({placeholders}) RETURNING id", row
    ).fetchone()[0]


def test_migrations_are_recorded(db):
    versions = [row[0] for row in db.execute("SELECT version FROM schema_migrations")]
    assert versions == [version for version, _ in available_migrations()]
    assert "0001_postings" in versions


def test_migrate_twice_is_a_no_op(db):
    before = db.execute("SELECT version, applied_at FROM schema_migrations").fetchall()
    assert migrate(db) == []
    after = db.execute("SELECT version, applied_at FROM schema_migrations").fetchall()
    assert after == before


def test_migrate_refuses_an_open_transaction(db):
    db.autocommit = False
    db.execute("SELECT 1")
    with pytest.raises(RuntimeError, match="open transaction"):
        migrate(db)
    db.rollback()
    db.autocommit = True


def test_posting_defaults(db):
    posting_id = insert_posting(db)
    assert isinstance(posting_id, uuid.UUID)
    row = db.execute(
        "SELECT locations, departments, consecutive_misses, team, closed_at FROM postings"
    ).fetchone()
    assert row == ([], [], 0, None, None)


def test_duplicate_source_slug_source_id_is_rejected(db):
    insert_posting(db)
    with pytest.raises(psycopg.errors.UniqueViolation):
        insert_posting(db)


def test_same_source_id_in_another_feed_is_allowed(db):
    insert_posting(db)
    insert_posting(db, company_slug="other")
    insert_posting(db, source="lever")


@pytest.mark.parametrize("column", ["source", "workplace_type"])
def test_unknown_enum_value_is_rejected(db, column):
    with pytest.raises(psycopg.errors.CheckViolation):
        insert_posting(db, **{column: "x"})


def test_posting_raw_needs_an_existing_posting(db):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        db.execute(
            "INSERT INTO posting_raw (posting_id, fetched_at, content_hash, raw)"
            " VALUES (%s, %s, %s, %s)",
            (uuid.uuid4(), NOW, "hash", Jsonb({})),
        )


def test_posting_raw_accepts_an_existing_posting(db):
    posting_id = insert_posting(db)
    db.execute(
        "INSERT INTO posting_raw (posting_id, fetched_at, content_hash, raw)"
        " VALUES (%s, %s, %s, %s)",
        (posting_id, NOW, "hash", Jsonb({"id": 123})),
    )
    assert db.execute("SELECT raw FROM posting_raw").fetchone()[0] == {"id": 123}
