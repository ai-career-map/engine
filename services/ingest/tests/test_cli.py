import pytest
from engine_ingest import cli


def test_registry_list_prints_tab_separated_lines(capsys):
    assert cli.main(["registry", "list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 17
    assert lines[0] == "greenhouse\tanthropic\tAnthropic"
    assert lines[2] == "greenhouse\tscaleai\tScale AI"
    assert lines[-1] == "lever\tpalantir\tPalantir"
    assert all(len(line.split("\t")) == 3 for line in lines)


def test_migrate_without_database_url_exits_2(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert cli.main(["migrate"]) == 2
    assert "DATABASE_URL" in capsys.readouterr().err


def test_migrate_on_a_migrated_database_is_up_to_date(db, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", db.info.dsn)
    assert cli.main(["migrate"]) == 0
    assert capsys.readouterr().out == "up to date\n"


def test_migrate_on_an_empty_database_prints_applied_versions(db, monkeypatch, capsys):
    db.execute("DROP TABLE posting_raw, postings, schema_migrations")
    monkeypatch.setenv("DATABASE_URL", db.info.dsn)
    assert cli.main(["migrate"]) == 0
    assert capsys.readouterr().out == "0001_postings\n"


def test_no_command_is_a_usage_error():
    with pytest.raises(SystemExit) as exc:
        cli.main([])
    assert exc.value.code == 2
