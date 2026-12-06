"""The build engines: what builds a game, checks it and patches its source.

An engine is an upstream nxnative can build from. The default is nxnative
itself (config.ENGINE_URL and ENGINE_BRANCH), whose checkout the builder
keeps as engine.py's Engine does.
Another engine is a fork of nxnative with its own repository and branch,
checked out beside the builder's folder under upstreams/<id>/ (upstream_dir),
with its own work dir and output suffixes, so its builds stay apart from
nxnative's. A new engine joins by an entry in ENGINES and nothing else: the
catalog's table, the settings and the app's picker all follow the registry.

Which engine builds a game: the engine setting (config.engine: "auto", or an
engine's id), else the table of catalog/engines.json (title ID -> engine id,
checked by catalog/tools/engines_catalog.py and read here as EngineTable),
else the default engine. resolve_for() gives a game's engine id; the build
and the checks then ask that engine for its extra build arguments
(build_extra_args), whether it can check a NUP whole (supports_validate),
whether it builds for a platform (supports_platform), and the suffixes of
its build folders and outputs (work_dir_suffix, output_suffix). With the
engine setting "auto" and no table entry for a game, the default engine
builds it, exactly as before engines existed.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import titles
from .config import ENGINE_BRANCH, ENGINE_URL
from .i18n import t
from .paths import Paths

log = logging.getLogger(__name__)

# The engine setting's value that follows the catalog's table, then the
# default engine (config.engine).
AUTO = "auto"
DEFAULT_ENGINE_ID = "nxnative"
# The table file's schema version (catalog/schema/engines.schema.json).
SCHEMA = 1
# An engine id, as the table and the settings name one.
ENGINE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")


class UnknownEngine(ValueError):
    """An engine id the registry does not know."""


@dataclass(frozen=True)
class EngineSpec:
    """One build engine: an upstream of nxnative, and how it builds.

    id: its key in ENGINES, and in the table's entries and the settings.
    label: its name for the player (the app's picker and badges).
    upstream_url, branch: its git repository. The default engine's checkout
        is the builder's own (paths.engine, engine.py); another engine's goes
        under upstreams/<id>/ beside the builder's folder (upstream_dir).
    platforms: what it builds: "ios" (the IPA), "mac" (the app for this Mac);
        an iOS-only engine has ("ios",).
    work_dir_suffix: appended to the title ID of its build folders, which are
        "<title ID><work_dir_suffix>_build"; "" for the default engine, whose
        folders stay "<title ID>_build".
    output_suffix: appended to its outputs' names, before the extension
        ("<game> [<title ID>]<output_suffix>.ipa"); "" for the default engine.
    build_extra_args: arguments added to its build command, on top of the
        shared ones (build.py).
    supports_validate: whether it can check a NUP whole before its build
        (nxnative's scripts/pack_nup.py --verify, as checks.py runs it).
    """

    id: str
    label: str
    upstream_url: str
    branch: str
    platforms: tuple[str, ...] = ("ios", "mac")
    work_dir_suffix: str = ""
    output_suffix: str = ""
    build_extra_args: list[str] = field(default_factory=list)
    supports_validate: bool = True


ENGINES: dict[str, EngineSpec] = {
    DEFAULT_ENGINE_ID: EngineSpec(
        id=DEFAULT_ENGINE_ID,
        label="nxnative",
        upstream_url=ENGINE_URL,
        branch=ENGINE_BRANCH,
    ),
    "kid-with-sword": EngineSpec(
        id="kid-with-sword",
        label="Kid with Sword",
        upstream_url="https://github.com/cheemu21/kid-with-sword-remake.git",
        branch="L",
        platforms=("ios",),
        work_dir_suffix="kidwithsword",
        output_suffix="Kid with Sword",
        build_extra_args=[],
        supports_validate=True,
    ),
}
"""The registry: every engine the builder can build with, by id."""


def resolve(engine_id: str) -> EngineSpec:
    """The engine of ENGINE_ID; UnknownEngine naming the known ids if it is
    not one of them."""
    try:
        return ENGINES[engine_id]
    except KeyError:
        raise UnknownEngine(t("engines.unknown", engine_id=engine_id, engines=", ".join(sorted(ENGINES)))) from None


def list_engines() -> list[dict]:
    """Every engine of the registry, for the API (`api engines`) and the app's
    engine picker: its id, label, platforms and whether it checks NUPs."""
    return [
        {
            "id": spec.id,
            "label": spec.label,
            "platforms": list(spec.platforms),
            "supports_validate": spec.supports_validate,
        }
        for spec in ENGINES.values()
    ]


@dataclass
class EngineTable:
    """The title ID -> engine table of catalog/engines.json: DEFAULT, the
    engine of a game with no entry; GAMES, each entry's title ID (uppercase)
    with its engine id. catalog/tools/engines_catalog.py checks the file
    itself; here it is read leniently (load_table), so a file or an entry
    that does not parse is left out with a warning, never an error."""

    default: str = DEFAULT_ENGINE_ID
    games: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_json(cls, data: object) -> "EngineTable":
        """The table as DATA says it, the catalog file's JSON; entries that
        are not a title ID with an engine id are left out, with a warning."""
        table = cls()
        if not isinstance(data, dict):
            log.warning(t("engines.table_not_object"))
            return table
        if data.get("schema") != SCHEMA:
            log.warning(t("engines.table_schema", found=repr(data.get("schema")), expected=SCHEMA))
            return table
        default = data.get("default")
        if isinstance(default, str) and ENGINE_ID.match(default):
            table.default = default
        elif default is not None:
            log.warning(t("engines.table_default", found=repr(default)))
        games = data.get("games", [])
        if not isinstance(games, list):
            log.warning(t("engines.table_games_not_list"))
            return table
        for entry in games:
            if not isinstance(entry, dict):
                log.warning(t("engines.entry_not_object", entry=repr(entry)))
                continue
            title_id, engine = entry.get("titleId"), entry.get("engine")
            if isinstance(title_id, str) and titles.is_title_id(title_id) and isinstance(engine, str) and ENGINE_ID.match(engine):
                table.games[title_id.upper()] = engine
            else:
                log.warning(t("engines.entry_not_title_engine", entry=repr(entry)))
        return table


def load_table(path: Path) -> EngineTable:
    """The table at PATH: an empty one when there is no file, and one that
    does not parse left empty with a warning, never an error."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return EngineTable()
    except (OSError, ValueError) as error:
        log.warning(t("engines.table_parse", path=path, error=error))
        return EngineTable()
    return EngineTable.from_json(data)


def for_title_id(title_id: str, table: EngineTable | None) -> EngineSpec:
    """The engine that builds TITLE_ID in TABLE: its entry, else the table's
    default, else the default engine. An entry or a default naming an engine
    the registry does not know falls back to the default engine, with a
    warning: never silently. TABLE may be None, or the table
    catalog/tools/engines_catalog.py loads (same default and games)."""
    table = table if table is not None else EngineTable()
    engine_id = table.games.get((title_id or "").upper()) or table.default
    if engine_id in ENGINES:
        return ENGINES[engine_id]
    fallback = table.default if table.default in ENGINES else DEFAULT_ENGINE_ID
    log.warning(t("engines.unknown_engine_entry", title_id=title_id, engine=engine_id, fallback=fallback))
    return ENGINES[fallback]


def resolve_for(title_id: str, config, table: EngineTable | None) -> str:
    """The id of the engine that builds TITLE_ID: the engine setting when it
    names one (config.engine, anything but "auto"), else the table's entry,
    else the default. CONFIG is a config.Config."""
    choice = getattr(config, "engine", AUTO) or AUTO
    if choice != AUTO:
        return resolve(choice).id
    return for_title_id(title_id, table).id


def build_extra_args(engine_id: str) -> list[str]:
    """The arguments the engine's build command takes on top of the shared
    ones (build.py appends them)."""
    return list(resolve(engine_id).build_extra_args)


def supports_validate(engine_id: str) -> bool:
    """Whether the engine checks a NUP whole before building it (checks.py)."""
    return resolve(engine_id).supports_validate


def supports_platform(engine_id: str, platform: str) -> bool:
    """Whether the engine builds for PLATFORM ("ios" the IPA, "mac" the app
    for this Mac); the planner falls back to the default engine, with a
    warning, when it does not."""
    return platform in resolve(engine_id).platforms


def work_dir_suffix(engine_id: str) -> str:
    """The suffix of the engine's build folders: "<title ID><suffix>_build"."""
    return resolve(engine_id).work_dir_suffix


def output_suffix(engine_id: str) -> str:
    """The suffix of the engine's outputs' names, before the extension."""
    return resolve(engine_id).output_suffix


def upstream_dir(paths: Paths, engine_id: str) -> Path:
    """Where the engine's checkout goes: the builder's own nxnative checkout
    (paths.engine) for the default engine, which engine.py keeps; another
    engine's under upstreams/<id>/ beside the builder's folder."""
    spec = resolve(engine_id)
    if spec.id == DEFAULT_ENGINE_ID:
        return paths.engine
    return paths.root / "upstreams" / spec.id
