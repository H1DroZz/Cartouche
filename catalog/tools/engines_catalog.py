#!/usr/bin/env python3
"""Reads and checks catalog/engines.json: which build engine builds each game.

The Builder reads the same file as an EngineTable (cartouche_builder/
engines.py's load_table), leniently: an entry it cannot make sense of is
left out with a warning, and the game is built with the default engine.
This tool checks the file itself, as schema/engines.schema.json would:
what does not parse is refused, never warned away. An engine id the
registry does not know is no error either (KNOWN, when given): the entry
falls back to the file's default engine, with a warning, so a table entry
for an engine the Builder does not have yet changes nothing silently.

Usage: engines_catalog.py [PATH] (the repo's catalog/engines.json by default).
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger("engines_catalog")

SCHEMA = 1
TITLE_ID = re.compile(r"^[0-9A-F]{16}$")
ENGINE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
DEFAULT = "nxnative"  # the Builder's default engine (engines.DEFAULT_ENGINE_ID)

CATALOG = Path(__file__).resolve().parents[1] / "engines.json"


@dataclass
class EngineTable:
    """The table as the file says it: DEFAULT, the engine of a game with no
    entry; GAMES, each entry's title ID with its engine id. Same shape as
    cartouche_builder/engines.py's EngineTable, which reads the file at run
    time."""

    default: str = DEFAULT
    games: dict[str, str] = field(default_factory=dict)


def validate(data: object, known: set[str] | None = None) -> EngineTable:
    """The table as DATA says it; ValueError for what the schema refuses.
    KNOWN, when given, is the engine ids the registry knows: an entry naming
    another one falls back to the default engine, with a warning."""
    if not isinstance(data, dict):
        raise ValueError("not a JSON object")
    extra = set(data) - {"schema", "default", "games"}
    if extra:
        raise ValueError(f"keys the schema does not have: {', '.join(sorted(extra))}")
    if data.get("schema") != SCHEMA:
        raise ValueError(f"schema: {data.get('schema')!r}, not {SCHEMA}")
    default = data.get("default")
    if not isinstance(default, str) or not ENGINE_ID.match(default):
        raise ValueError(f"default: {default!r} is not an engine id")
    games = data.get("games")
    if not isinstance(games, list):
        raise ValueError("games: not a list")
    table = EngineTable(default=default)
    seen: set[str] = set()
    for entry in games:
        if not isinstance(entry, dict):
            raise ValueError(f"a game entry is not an object: {entry!r}")
        extra = set(entry) - {"titleId", "engine"}
        if extra:
            raise ValueError(f"a game entry's keys the schema does not have: {', '.join(sorted(extra))}")
        title_id, engine = entry.get("titleId"), entry.get("engine")
        if not isinstance(title_id, str) or not TITLE_ID.match(title_id):
            raise ValueError(f"titleId: {title_id!r} is not 16 hex digits")
        if title_id in seen:
            raise ValueError(f"titleId {title_id} is in the table twice")
        seen.add(title_id)
        if not isinstance(engine, str) or not ENGINE_ID.match(engine):
            raise ValueError(f"{title_id}: engine {engine!r} is not an engine id")
        if known is not None and engine not in known:
            log.warning("%s: engine %r is not one the registry knows; it is built with the default engine %r", title_id, engine, default)
            continue
        table.games[title_id] = engine
    return table


def load(path: Path, known: set[str] | None = None) -> EngineTable:
    """The table at PATH, checked as the schema would."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return validate(data, known=known)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("path", nargs="?", type=Path, default=CATALOG)
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    try:
        table = load(args.path)
    except (OSError, ValueError) as error:
        print(f"{args.path}: {error}", file=sys.stderr)
        return 1
    print(f"{args.path}: schema {SCHEMA}, default {table.default}, {len(table.games)} game(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
