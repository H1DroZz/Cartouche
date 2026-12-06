"""Force build (« Compiler quand même »), strictly opt-in: a game whose NUP
was found damaged (checks.py) is built anyway, once, with nxnative's
--allow-damaged, which packs its damaged files as they are.

Without the player asking for it, nothing changes: the plan leaves the game
out (planner.py, reason "damaged"), and no --allow-damaged ever reaches
nxnative's command line (build.py, batch.py).

The flag is one-shot (queue.py, batch.py): it is consumed by the one build
attempt it was confirmed for, success or failure, and never reaches another
batch. The app asks for it explicitly, listing the warnings first (api
nup-warnings, checks.states), as NX2Apple's takeOverrideFlag does.

The texts of the keys below are translated in Engine.xcstrings, added with
this feature.
"""

from __future__ import annotations

from .i18n import t

# The keys of the texts this module says, translated in Engine.xcstrings.
# Referenced through these constants so that the texts land with the catalog.
KEY_FLAG = "force.flag"  # a forced build passed --allow-damaged to nxnative
KEY_FILES = "force.warning_files"  # damaged files of the NUP
KEY_CONTAINER = "force.warning_container"  # the NUP's container itself
KEY_UNKNOWN = "force.warning_unknown"  # the check could not tell

# The kinds of warnings warnings_of makes of a check's verdict.
FILES = "files"
CONTAINER = "container"
UNKNOWN = "unknown"


def warnings_of(verdict: dict | None) -> list[dict]:
    """The integrity warnings of a NUP check's verdict (checks.py):
    [{"kind": "files"|"container"|"unknown", "files": n, "damaged": m}].
    Empty for a sound NUP, one not checked yet (VERDICT None), or one that
    could not be read as a verdict at all: those are not warnings, the NUP
    is built as it is, or left out by the plan as before."""
    if not verdict:
        return []
    result = verdict.get("result")
    files = int(verdict.get("files") or 0)
    damaged = int(verdict.get("damaged") or 0)
    if result == "damaged" and damaged > 0:
        return [{"kind": FILES, "files": files, "damaged": damaged}]
    if result == "damaged":
        # The container itself: cut short, or its table of contents damaged.
        return [{"kind": CONTAINER, "files": files, "damaged": 0}]
    if result == "unknown":
        return [{"kind": UNKNOWN, "files": files, "damaged": 0}]
    return []


def line_of(warning: dict) -> str:
    """One warning in the player's words."""
    kind = warning.get("kind")
    if kind == FILES:
        return t(KEY_FILES, damaged=warning.get("damaged") or 0, files=warning.get("files") or 0)
    if kind == CONTAINER:
        return t(KEY_CONTAINER)
    return t(KEY_UNKNOWN)


def text_of(warnings: list[dict]) -> str:
    """The warnings as one text, for the plan's details."""
    return " ".join(line_of(w) for w in warnings)


def report_lines(entry) -> list[str]:
    """What the report says of a forced build (report.py): each warning, and
    that --allow-damaged went to nxnative. Empty for a build that was not
    forced, or forced without any warning (nothing to allow)."""
    warnings = getattr(entry, "warnings", None) or []
    lines = [line_of(w) for w in warnings]
    if lines and "forced" in (getattr(entry, "reasons", None) or []):
        lines.append(t(KEY_FLAG))
    return lines


def flag_line(name: str) -> str:
    """What the batch's log says when a forced build passes --allow-damaged."""
    return t(KEY_FLAG, name=name)
