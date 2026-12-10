"""The company registry: the list of company feeds to poll."""

import re
import tomllib
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

SOURCES = ("greenhouse", "ashby", "lever")
SLUG_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_KEYS = ("source", "slug", "name")


class RegistryError(ValueError):
    """Raised when the registry file is invalid."""


@dataclass(frozen=True)
class Company:
    source: str
    slug: str
    name: str


def _read(path: Path | str | None) -> str:
    if path is None:
        return (
            resources.files("engine_ingest").joinpath("registry.toml").read_text(encoding="utf-8")
        )
    return Path(path).read_text(encoding="utf-8")


def load_registry(path: Path | str | None = None) -> list[Company]:
    """Load and validate the registry; `path=None` reads the packaged file."""
    try:
        data = tomllib.loads(_read(path))
    except tomllib.TOMLDecodeError as exc:
        raise RegistryError(f"registry is not valid TOML: {exc}") from exc

    unknown_top = set(data) - {"company"}
    if unknown_top:
        raise RegistryError(f"unknown top-level keys: {', '.join(sorted(unknown_top))}")
    entries = data.get("company", [])
    if not isinstance(entries, list):
        raise RegistryError("'company' must be an array of tables ([[company]])")

    companies: list[Company] = []
    seen: set[tuple[str, str]] = set()
    for index, entry in enumerate(entries, start=1):
        where = f"company #{index}"
        if not isinstance(entry, dict):
            raise RegistryError(f"{where}: must be a table")
        missing = [key for key in _KEYS if key not in entry]
        if missing:
            raise RegistryError(f"{where}: missing key(s): {', '.join(missing)}")
        unknown = sorted(set(entry) - set(_KEYS))
        if unknown:
            raise RegistryError(f"{where}: unknown key(s): {', '.join(unknown)}")
        for key in _KEYS:
            if not isinstance(entry[key], str):
                raise RegistryError(f"{where}: {key} must be a string")
        source, slug, name = entry["source"], entry["slug"], entry["name"]
        if source not in SOURCES:
            raise RegistryError(f"{where}: source {source!r} is not one of {', '.join(SOURCES)}")
        if not SLUG_PATTERN.fullmatch(slug):
            raise RegistryError(f"{where}: slug {slug!r} does not match {SLUG_PATTERN.pattern}")
        if not name.strip():
            raise RegistryError(f"{where}: name is empty")
        if (source, slug) in seen:
            raise RegistryError(f"{where}: duplicate source and slug ({source}, {slug})")
        seen.add((source, slug))
        companies.append(Company(source=source, slug=slug, name=name))
    return companies
