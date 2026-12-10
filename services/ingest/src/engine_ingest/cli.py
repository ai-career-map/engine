"""The `ingest` command line."""

import argparse
import sys

from engine_core import db

from engine_ingest.registry import load_registry


def _migrate(_args: argparse.Namespace) -> int:
    try:
        url = db.database_url()
    except db.DatabaseUrlMissing:
        print(
            f"error: {db.DATABASE_URL_ENV} is not set; set it to a Postgres connection string, "
            f"for example postgresql://engine@127.0.0.1:5432/engine",
            file=sys.stderr,
        )
        return 2
    with db.connect(url) as conn:
        applied = db.migrate(conn)
    if applied:
        for version in applied:
            print(version)
    else:
        print("up to date")
    return 0


def _registry_list(_args: argparse.Namespace) -> int:
    for company in load_registry():
        print(f"{company.source}\t{company.slug}\t{company.name}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ingest", description="Ingest public job postings.")
    commands = parser.add_subparsers(dest="command", required=True)

    migrate = commands.add_parser("migrate", help="apply database migrations")
    migrate.set_defaults(func=_migrate)

    registry = commands.add_parser("registry", help="the company registry")
    registry_commands = registry.add_subparsers(dest="registry_command", required=True)
    registry_list = registry_commands.add_parser("list", help="print the registered companies")
    registry_list.set_defaults(func=_registry_list)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
