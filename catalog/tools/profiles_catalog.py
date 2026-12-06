#!/usr/bin/env python3
"""Checks catalog/profiles.json as catalog/schema/profiles.schema.json says,
plus what a schema cannot say: every game's profile is one the register lists
(or the default "nxnative"), and no title ID or profile id appears twice.

The builder reads the file leniently (cartouche_builder/profiles.py:
an entry it cannot take is left out and the game falls back to the default
profile, with a warning). This tool is for the file itself, so a problem is
an error here, named where it is.

usage: profiles_catalog.py [FILE ...]   (default: catalog/profiles.json)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1]
PROFILES = CATALOG / "profiles.json"
SCHEMA = CATALOG / "schema" / "profiles.schema.json"

# The profile that is no overlay: nxnative's own profile builds the game.
DEFAULT_PROFILE = "nxnative"
# The table file's schema version (catalog/schema/profiles.schema.json).
SCHEMA_VERSION = 1
TITLE_ID = re.compile(r"^[0-9A-F]{16}$")
PROFILE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
LABEL_MAX = 60
TOP_KEYS = ("schema", "default", "profiles", "games")
PROFILE_KEYS = ("id", "label")
GAME_KEYS = ("titleId", "profile")


class CatalogError(ValueError):
    """The file does not hold what profiles.schema.json says."""


def _keys(entry: object, where: str, wanted: tuple[str, ...], found: list[str]) -> None:
    if not isinstance(entry, dict):
        found.append(f"{where}: not a JSON object")
        return
    for key in entry:
        if key not in wanted:
            found.append(f"{where}.{key}: unknown key (the schema allows {', '.join(wanted)})")
    for key in wanted:
        if key not in entry:
            found.append(f"{where}: missing key {key!r}")


def problems(data: object) -> list[str]:
    """Everything profiles.schema.json, and the references between its parts,
    refuse in DATA (the parsed table): one message per problem, each naming
    where it is."""
    found: list[str] = []
    if not isinstance(data, dict):
        return ["the table is not a JSON object"]
    _keys(data, "the table", TOP_KEYS, found)
    if found:
        return found
    if data["schema"] != SCHEMA_VERSION:
        found.append(f"schema: {data['schema']!r} is not {SCHEMA_VERSION}")
    profiles = data["profiles"]
    if not isinstance(profiles, list) or not profiles:
        found.append("profiles: not a non-empty list")
        profiles = []
    ids: set[str] = set()
    for i, spec in enumerate(profiles):
        where = f"profiles[{i}]"
        before = len(found)
        _keys(spec, where, PROFILE_KEYS, found)
        if len(found) != before or not isinstance(spec, dict):
            continue
        pid, label = spec["id"], spec["label"]
        if not isinstance(pid, str) or not PROFILE_ID.match(pid):
            found.append(f"{where}.id: {pid!r} is not a profile id (lowercase, digits, dashes, 40 at most)")
        elif pid in ids:
            found.append(f"{where}.id: {pid!r} is already listed")
        else:
            ids.add(pid)
        if not isinstance(label, str) or not 1 <= len(label) <= LABEL_MAX:
            found.append(f"{where}.label: {label!r} is not a name of 1 to {LABEL_MAX} characters")
    known = ids | {DEFAULT_PROFILE}
    default = data["default"]
    if not isinstance(default, str) or default not in known:
        found.append(f"default: {default!r} is not \"{DEFAULT_PROFILE}\" or a listed profile id ({', '.join(sorted(ids))})")
    games = data["games"]
    if not isinstance(games, list):
        found.append("games: not a list")
        return found
    seen: set[str] = set()
    for i, entry in enumerate(games):
        where = f"games[{i}]"
        before = len(found)
        _keys(entry, where, GAME_KEYS, found)
        if len(found) != before or not isinstance(entry, dict):
            continue
        title_id, profile = entry["titleId"], entry["profile"]
        if not isinstance(title_id, str) or not TITLE_ID.match(title_id):
            found.append(f"{where}.titleId: {title_id!r} is not 16 uppercase hexadecimal digits")
        elif title_id in seen:
            found.append(f"{where}.titleId: {title_id} is already listed")
        else:
            seen.add(title_id)
        if not isinstance(profile, str) or profile not in known:
            found.append(f"{where}.profile: {profile!r} is not \"{DEFAULT_PROFILE}\" or a listed profile id ({', '.join(sorted(ids))})")
    return found


def load(path: Path = PROFILES) -> dict:
    """The table at PATH, parsed and checked; CatalogError naming every
    problem when the schema or the references refuse it."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise CatalogError(f"{path}: not UTF-8 JSON ({error})") from error
    found = problems(data)
    if found:
        raise CatalogError(f"{path}:\n  " + "\n  ".join(found))
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="*", type=Path, default=[PROFILES],
                        help="the table files to check (default: catalog/profiles.json)")
    args = parser.parse_args(argv)
    bad = 0
    for path in args.files:
        try:
            load(path)
        except CatalogError as error:
            print(error, file=sys.stderr)
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main())
