"""Performance profiles per game: a layer over nxnative's own game profiles
(dm/games/<title ID>/game.tsv in its checkout), for the best performance in
the games a profile names.

nxnative's build reads extra profile folders from the environment:
DM_GAMES_DIR, a list of folders separated by os.pathsep, each holding
<title ID>/game.tsv (and optionally patches.py), and DM_GAMES_FIRST=1 to
search them before the repository's own dm/games — the first folder that has
a game's game.tsv wins, whole (nxnative's dm/games/game.py: find_dir), and
scripts/build_ipa_from_nsp.py composes the two variables the same way for its
own provisional profiles (:2796), also loading every */patches.py of
DM_GAMES_DIR (:1851). Cartouche's profiles are such folders, under
catalog/profiles/<profile id>/<title ID>/game.tsv, and the table
catalog/profiles.json says which profile builds which game.

The default profile, "nxnative", is no overlay at all: nxnative's own profile
builds the game, exactly as before this layer existed. Without
catalog/profiles.json, resolve_for answers "nxnative" for every game and
build_env changes no environment. Note modcode.py pops DM_GAMES_DIR before
running the rewriter on a mod: the overlay reaches the build, not a mod's
preparation.

catalog/tools/profiles_catalog.py checks catalog/profiles.json itself; here
the file is read leniently (load_table), so a file or an entry that does not
parse is left out with a warning, never an error.

For the orchestrator, wired after this file: `api profiles` answers
list_profiles() and describe(title_id, table), a choice is kept through the
table, and a build runs with build_env(resolve_for(title_id, table), env,
table.overlay_root).
"""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import titles
from .i18n import t

log = logging.getLogger(__name__)

# The profile that is no overlay: nxnative's own profile in its checkout
# builds the game, as before this layer existed.
DEFAULT_PROFILE = "nxnative"
# The table file's schema version (catalog/schema/profiles.schema.json).
SCHEMA = 1
# A profile id, as the table and the folders under catalog/profiles/ name one.
PROFILE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
# The environment nxnative's build script reads the extra profile folders
# from, and the one that gives them priority over its own dm/games.
GAMES_DIR = "DM_GAMES_DIR"
GAMES_FIRST = "DM_GAMES_FIRST"
# The file of one game's overlay profile inside a profile folder.
PROFILE_FILE = "game.tsv"


def catalog_root() -> Path:
    """The catalog/ folder: CARTOUCHE_CATALOG when it names one, else the
    repository's when the engine runs from a checkout, else ./catalog."""
    forced = os.environ.get("CARTOUCHE_CATALOG")
    if forced:
        return Path(forced)
    repo = Path(__file__).resolve().parents[2] / "catalog"
    if (repo / "profiles.json").is_file() or (repo / "profiles").is_dir():
        return repo
    return Path.cwd() / "catalog"


def table_path(root: Path | None = None) -> Path:
    """The table file: catalog/profiles.json under ROOT."""
    return (root or catalog_root()) / "profiles.json"


def overlay_root(root: Path | None = None) -> Path:
    """The folder that holds one subfolder per profile: catalog/profiles/."""
    return (root or catalog_root()) / "profiles"


@dataclass
class ProfileTable:
    """The title ID -> profile table of catalog/profiles.json: DEFAULT, the
    profile of a game with no entry ("nxnative": no overlay); PROFILES, each
    profile's id with its label; GAMES, each entry's title ID (uppercase) with
    its profile id; REJECTED, each entry left out, its title ID as written
    with the profile it named, for the warning a game's answer carries.
    catalog/tools/profiles_catalog.py checks the file itself; here it is read
    leniently (from_json), so an entry that does not parse is left out with
    a warning, never an error."""

    default: str = DEFAULT_PROFILE
    profiles: dict[str, str] = field(default_factory=dict)  # id -> label
    games: dict[str, str] = field(default_factory=dict)  # title ID -> profile id
    rejected: dict[str, str] = field(default_factory=dict)  # as written -> as written
    source: Path | None = None  # the profiles.json the table was read from

    def known(self) -> set[str]:
        """Every profile id the table accepts: the register's, plus the
        default profile, which is no overlay."""
        return set(self.profiles) | {DEFAULT_PROFILE}

    @property
    def overlay_root(self) -> Path:
        """The folder the table's overlays live under: profiles/ beside the
        profiles.json the table was read from."""
        return self.source.parent / "profiles" if self.source else overlay_root()

    @classmethod
    def from_json(cls, data: object) -> "ProfileTable":
        """The table as DATA says it, the catalog file's JSON; entries that
        are not a title ID with a known profile are left out, with a warning,
        and kept in REJECTED for the game's answer."""
        table = cls()
        if not isinstance(data, dict):
            log.warning(t("profiles.table_not_object"))
            return table
        if data.get("schema") != SCHEMA:
            log.warning(t("profiles.table_schema", found=repr(data.get("schema")), expected=SCHEMA))
            return table
        specs = data.get("profiles", [])
        if isinstance(specs, list):
            for spec in specs:
                if isinstance(spec, dict):
                    pid, label = spec.get("id"), spec.get("label")
                    if isinstance(pid, str) and PROFILE_ID.match(pid) and isinstance(label, str) and label:
                        table.profiles[pid] = label
                    else:
                        log.warning(t("profiles.profile_entry_invalid", spec=repr(spec)))
                else:
                    log.warning(t("profiles.profile_entry_not_object", spec=repr(spec)))
        else:
            log.warning(t("profiles.profiles_not_list"))
        known = table.known()
        default = data.get("default")
        if isinstance(default, str) and default in known:
            table.default = default
        elif default is not None:
            log.warning(t("profiles.table_default", found=repr(default), fallback=DEFAULT_PROFILE))
        games = data.get("games", [])
        if not isinstance(games, list):
            log.warning(t("profiles.games_not_list"))
            return table
        for entry in games:
            if not isinstance(entry, dict):
                log.warning(t("profiles.entry_not_object", entry=repr(entry)))
                continue
            title_id, profile = entry.get("titleId"), entry.get("profile")
            if isinstance(title_id, str) and titles.is_title_id(title_id) and isinstance(profile, str) and profile in known:
                table.games[title_id.upper()] = profile
            else:
                log.warning(t("profiles.entry_not_title_profile", entry=repr(entry)))
                if isinstance(title_id, str):
                    table.rejected[title_id] = profile if isinstance(profile, str) else ""
        return table


def load_table(paths) -> ProfileTable:
    """The table of the first profiles.json found among PATHS (one path or an
    iterable of them): an empty one when there is no file — every game is
    then built with the default profile, exactly as before this layer — and
    one that does not parse left empty with a warning, never an error."""
    if isinstance(paths, (str, Path)):
        paths = [paths]
    for path in paths:
        path = Path(path)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            continue
        except (OSError, ValueError) as error:
            log.warning(t("profiles.table_parse", path=path, error=error))
            return ProfileTable()
        table = ProfileTable.from_json(data)
        table.source = path
        return table
    return ProfileTable()


def load_default_table() -> ProfileTable:
    """The table of catalog/profiles.json (table_path())."""
    return load_table(table_path())


def set_game(table: ProfileTable, title_id: str, profile_id: str) -> None:
    """Sets the game's profile in TABLE to PROFILE_ID (one known() accepts):
    a game set to the default is taken out of the table's games, as if never
    listed."""
    tid = title_id.upper()
    table.rejected.pop(tid, None)
    table.rejected.pop(title_id, None)
    if profile_id == table.default:
        table.games.pop(tid, None)
    else:
        table.games[tid] = profile_id


def save_table(table: ProfileTable, path: Path | None = None) -> Path:
    """Writes TABLE to its profiles.json (PATH, else the table's source, else
    table_path()): the catalog file the next start reads back."""
    path = Path(path) if path is not None else (table.source or table_path())
    data = {
        "schema": SCHEMA,
        "default": table.default,
        "profiles": [{"id": pid, "label": label} for pid, label in table.profiles.items()],
        "games": [{"titleId": tid, "profile": pid} for tid, pid in sorted(table.games.items())],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    table.source = path
    return path


def list_profiles(table: ProfileTable | None = None) -> list[dict]:
    """Every profile the picker offers, for the API (`api profiles`) and the
    app's: the default one first ("nxnative": nxnative's own profile, no
    overlay), then the register's in the table's order, each with its id,
    label and whether it is the default."""
    table = table if table is not None else load_default_table()
    out = [{"id": table.default, "label": table.profiles.get(table.default, table.default), "default": True}]
    for pid, label in table.profiles.items():
        if pid != table.default:
            out.append({"id": pid, "label": label, "default": False})
    return out


def resolve_for(title_id: str, table: ProfileTable | None = None) -> str:
    """The id of the profile that builds TITLE_ID in TABLE: its entry, else
    the table's default — the explicit fallback, which is "nxnative" and no
    overlay at all. An entry naming a profile the register does not know was
    left out at load with a warning, so the fallback answers here too, never
    silently. TABLE may be None, for the default table."""
    table = table if table is not None else load_default_table()
    profile = table.games.get((title_id or "").upper()) or table.default
    if profile in table.known():
        return profile
    log.warning(t("profiles.unknown_profile_entry", title_id=title_id, profile=profile, fallback=table.default))
    return table.default


def overlay_dirs(profile_id: str, root: Path | None = None) -> list[Path]:
    """The DM_GAMES_DIR folders of PROFILE_ID: catalog/profiles/<id>/ under
    ROOT (the table's profiles/ when the table was read from a file), which
    holds <title ID>/game.tsv per game the profile tunes. The default profile
    has none, and a profile folder that is not there is left out: nxnative's
    own profile builds the game either way."""
    if profile_id == DEFAULT_PROFILE:
        return []
    folder = (root or overlay_root()) / profile_id
    return [folder] if folder.is_dir() else []


def overlay_applies(profile_id: str, title_id: str, root: Path | None = None) -> bool:
    """Whether PROFILE_ID's overlay holds TITLE_ID: a game.tsv under one of
    the profile's folders. Without it nxnative finds no profile for the game
    in DM_GAMES_DIR and takes its own, so the overlay changes nothing for
    that game."""
    tid = (title_id or "").upper()
    return any((d / tid / PROFILE_FILE).is_file() for d in overlay_dirs(profile_id, root))


def build_env(profile_id: str, base_env: dict[str, str], root: Path | None = None) -> dict:
    """BASE_ENV with PROFILE_ID's overlay composed in, for nxnative's build
    script: DM_GAMES_DIR lists the profile's folders first, then what the
    environment already had (kept, never dropped), and DM_GAMES_FIRST=1 gives
    them priority over the repository's dm/games. The default profile, or one
    whose folder is not there, changes nothing: no DM_GAMES_DIR is added and
    an existing one is left as it is — the same build as before this layer."""
    env = dict(base_env)
    dirs = [str(d) for d in overlay_dirs(profile_id, root)]
    if not dirs:
        return env
    have = [d for d in env.get(GAMES_DIR, "").split(os.pathsep) if d]
    env[GAMES_DIR] = os.pathsep.join(dirs + [d for d in have if d not in dirs])
    env[GAMES_FIRST] = "1"
    return env


def describe(title_id: str, table: ProfileTable | None = None) -> dict:
    """TITLE_ID's profile, for the API (`api profiles <title ID>`) and the
    app's picker: the resolved profile with its label, whether it is the
    default, whether the table lists the game, the overlay folder and whether
    it holds the game's game.tsv, and the warning when the table's entry was
    left out."""
    table = table if table is not None else load_default_table()
    tid = (title_id or "").upper()
    root = table.overlay_root
    profile = resolve_for(tid, table)
    dirs = overlay_dirs(profile, root)
    applies = overlay_applies(profile, tid, root)
    warning = None
    if tid in table.rejected or (title_id or "") in table.rejected:
        found = table.rejected.get(tid) or table.rejected.get(title_id or "", "")
        warning = t("profiles.unknown_profile_fallback", found=found, profile=profile)
    note = None
    if profile != table.default and dirs and not applies:
        note = t("profiles.no_overlay_for_game", profile=profile)
    return {
        "title_id": tid,
        "profile": profile,
        "label": table.profiles.get(profile, profile),
        "default": profile == table.default,
        "listed": tid in table.games,
        "overlay_dir": str(dirs[0]) if dirs else None,
        "overlay_applies": applies,
        "warning": warning,
        "note": note,
    }
