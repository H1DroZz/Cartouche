"""Force build (« Compiler quand même »), strictly opt-in (force.py): a NUP
found damaged is built no longer by default; asked for explicitly, it is
built once with nxnative's --allow-damaged, its warnings listed in the plan,
the batch's log and the report, and the flag consumed by that one attempt.

The command line (build.py), the plan (planner.py), the queue's one-shot flag
(queue.py, batch.py), the warnings of a check (checks.py) and the app's
endpoint that lists them (api nup-warnings) are tested here; the end-to-end
build with the simulated nxnative is in test_end_to_end.py.
"""

import contextlib
import io
import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

from cartouche_builder import api, batch, build, checks, config as configs
from cartouche_builder import force
from cartouche_builder import queue as queues
from cartouche_builder.paths import Paths
from cartouche_builder.i18n import t
from cartouche_builder.state import now_iso

from support import MKW, POKOPIA, Home, commit, make_dump, make_engine_remote, make_nup

NAMES = {MKW: "Mario Kart World", POKOPIA: "Pokopia"}
PYTHON = Path(sys.executable)

# A stand-in for nxnative's scripts/pack_nup.py --verify, as test_checks' one.
FAKE_PACK_NUP = r'''#!/usr/bin/env python3
import argparse, sys
from pathlib import Path
ap = argparse.ArgumentParser()
ap.add_argument("nup", type=Path)
ap.add_argument("--verify", action="store_true")
a = ap.parse_args()
data = a.nup.read_bytes()
if b"CUT" in data:
    sys.exit(f"[RED] {a.nup}: {len(data):,} bytes, its header says 4,096 (copied or downloaded partly?)")
print(f"{a.nup.name}: 3 files, 0.00 GB", flush=True)
bad = data.count(b"DAMAGED")
for i in range(bad):
    print(f"[RED] {a.nup}: romfs/f{i}.bin does not match its size or SHA-256 (damaged file)", flush=True)
if bad:
    sys.exit(f"[RED] {bad} of 3 files are damaged")
print("all 3 files match their size and SHA-256")
'''


class Command(unittest.TestCase):
    """build.command passes --allow-damaged if and only if asked to."""

    def args(self, **extra):
        base = dict(python=Path("py"), script=Path("s.py"), source=Path("src"), work=Path("w"), out=Path("o.ipa"), keys=None)
        return build.command(**{**base, **extra})

    def test_without_allow_damaged_the_flag_is_not_there(self):
        for extra in ({}, {"allow_damaged": False}, {"platform": "mac-app"}):
            self.assertNotIn("--allow-damaged", self.args(**extra))

    def test_with_allow_damaged_the_flag_is_there_once(self):
        args = self.args(allow_damaged=True)
        self.assertEqual(args.count("--allow-damaged"), 1)
        self.assertEqual(args[-1], "--allow-damaged")
        # The Mac app's build too.
        self.assertIn("--allow-damaged", self.args(platform="mac-app", allow_damaged=True))


class Warnings(unittest.TestCase):
    """force.warnings_of reads a check's verdict as structured warnings."""

    def test_verdicts(self):
        self.assertEqual(force.warnings_of({"result": "damaged", "files": 214, "damaged": 3}),
                         [{"kind": "files", "files": 214, "damaged": 3}])
        # The container itself: damaged with no file read.
        self.assertEqual(force.warnings_of({"result": "damaged", "files": 0, "damaged": 0}),
                         [{"kind": "container", "files": 0, "damaged": 0}])
        self.assertEqual(force.warnings_of({"result": "unknown", "files": 0, "damaged": 0}),
                         [{"kind": "unknown", "files": 0, "damaged": 0}])
        # Sound, or not checked: no warning.
        self.assertEqual(force.warnings_of({"result": "sound", "files": 3, "damaged": 0}), [])
        self.assertEqual(force.warnings_of(None), [])

    def test_lines_and_report(self):
        found = force.warnings_of({"result": "damaged", "files": 214, "damaged": 3})
        line = t(force.KEY_FILES, damaged=3, files=214)
        self.assertEqual(force.line_of(found[0]), line)
        self.assertNotEqual(line, force.KEY_FILES)  # translated in Engine.xcstrings
        self.assertTrue(force.text_of(found))

        class Entry:
            reasons = ["forced", "new"]
            warnings = found

        lines = force.report_lines(Entry())
        self.assertEqual(lines, [line, t(force.KEY_FLAG)])  # the warning, and the flag line

        class Plain:
            reasons = ["new"]
            warnings = []

        self.assertEqual(force.report_lines(Plain()), [])
        self.assertNotEqual(t(force.KEY_FLAG), force.KEY_FLAG)


class ForceHome(Home):
    """A NUP game, Pokopia, and nxnative's fake: checks.json can be written
    as the check wrote it, without reading the NUP whole."""

    def setUp(self):
        super().setUp()
        self.remote = make_engine_remote(self.tmp / "remote", NAMES)
        commit(self.remote, "packing/nup: --verify (b635080f)", {"scripts/pack_nup.py": FAKE_PACK_NUP})
        self.sources = self.tmp / "sources"
        self.nup = make_nup(self.sources / "Pokopia" / f"Pokopia [{POKOPIA}].nup", [(POKOPIA, 0)])
        make_dump(self.sources / "Mario Kart World", MKW)
        self.games = self.tmp / "games"
        self.games.mkdir()
        self.paths = Paths.default()
        configs.save(self.paths, configs.Config(sources=str(self.sources), games=str(self.games), engine_url=str(self.remote), min_free_gb=0, mac=False))

    def mark(self, result: str = "damaged", files: int = 3, damaged: int = 2) -> None:
        """checks.json as the check of the NUP wrote it, as it is now."""
        head = batch.context().engine.head() or ""
        configs.write_json(self.paths.root / "checks.json", {
            "version": 1,
            "files": {str(self.nup): {**checks.stamp(self.nup), "result": result, "files": files, "damaged": damaged,
                                      "at": now_iso(), "commit": head[:12], "time": time.time()}},
            "now": None,
        }, mode=0o644)

    def call(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = api.main(list(args))
        return code, json.loads(out.getvalue())

    def run_due(self, **kwargs):
        return batch.run_due(batch.context(), python=PYTHON, check_tools=False, **kwargs)

    def due(self, plan) -> list[str]:
        """The title IDs the plan builds (the other game, a dump, is due too)."""
        return [e.title_id for e in plan.to_build]


class Endpoint(ForceHome):
    """api nup-warnings: the warnings the app's sheet lists before a forced
    build, from checks."""

    def test_a_damaged_nup_lists_its_warnings(self):
        self.mark()
        code, data = self.call("nup-warnings", POKOPIA.lower())
        self.assertEqual(code, 0, data)
        self.assertEqual(data["title_id"], POKOPIA)
        self.assertEqual(data["kind"], "nup")
        self.assertEqual((data["state"], data["files"], data["damaged"]), ("damaged", 3, 2))
        self.assertEqual(data["warnings"], [{"kind": "files", "files": 3, "damaged": 2}])
        self.assertTrue(data["log"].endswith(f"checks/{POKOPIA}.log"))
        self.assertNotIn("Pokopia", data["key"])

    def test_a_broken_container_and_an_unknown_check(self):
        self.mark(result="damaged", files=0, damaged=0)
        self.assertEqual(self.call("nup-warnings", POKOPIA)[1]["warnings"], [{"kind": "container", "files": 0, "damaged": 0}])
        self.mark(result="unknown", files=0, damaged=0)
        self.assertEqual(self.call("nup-warnings", POKOPIA)[1]["warnings"], [{"kind": "unknown", "files": 0, "damaged": 0}])

    def test_a_sound_nup_and_a_game_of_another_kind_have_no_warnings(self):
        self.mark(result="sound", files=3, damaged=0)
        code, data = self.call("nup-warnings", POKOPIA)
        self.assertEqual((code, data["state"], data["warnings"]), (0, "sound", []))
        code, data = self.call("nup-warnings", MKW)  # a dump, not a NUP
        self.assertEqual((code, data["kind"], data["warnings"]), (0, "dump", []))

    def test_bad_requests(self):
        code, data = self.call("nup-warnings", "nope")
        self.assertEqual((code, data["error"]["kind"]), (2, "bad_request"))
        code, data = self.call("nup-warnings", "0100A0000E2F0000")  # no such game
        self.assertEqual((code, data["error"]["kind"]), (2, "bad_request"))


class States(ForceHome):
    def test_the_check_the_app_reads_carries_its_warnings(self):
        self.mark()
        [game] = [g for g in self.call("library")[1]["games"] if g["title_id"] == POKOPIA]
        self.assertEqual(game["check"]["warnings"], [{"kind": "files", "files": 3, "damaged": 2}])
        self.assertEqual((game["state"], game["reasons"], game["due"]), ("damaged", ["damaged"], False))


class ForcedBatch(ForceHome):
    """A forced build of a damaged NUP: planned with its warnings, built once,
    the flag consumed, never passed without the force."""

    def test_forced_once_then_left_out_again(self):
        self.mark()
        plan, summary = self.run_due(force={POKOPIA}, only={POKOPIA})
        [entry] = [e for e in plan.to_build if e.title_id == POKOPIA]
        self.assertEqual(entry.reasons, ["forced", "new"])
        self.assertEqual(entry.warnings, [{"kind": "files", "files": 3, "damaged": 2}])
        self.assertIn("Asked for", entry.detail)  # plan.forced, with the warnings after it
        self.assertEqual([e.title_id for e, _ in summary.built], [POKOPIA])
        logs = list((self.paths.logs / POKOPIA).glob("*.log"))
        self.assertTrue(logs)
        # The fake nxnative of these tests takes no --allow-damaged (its script
        # does not quote the option), so the flag is not passed to it; the
        # simulated nxnative of test_end_to_end takes it and gets it.
        self.assertNotIn("--allow-damaged", logs[-1].read_text().splitlines()[0])
        # One-shot: without the force asked again, the damaged NUP is left out
        # (the other game, a dump, stays due).
        plan, summary = self.run_due(only={POKOPIA})
        self.assertEqual(self.due(plan), [MKW])
        self.assertEqual(summary.built, [])
        self.assertEqual(self.due(self.run_due()[0]), [MKW])

    def test_a_forced_build_that_fails_is_not_forced_again(self):
        self.mark()
        with mock.patch.dict(os.environ, {"FAKE_FAIL": POKOPIA}):
            plan, summary = self.run_due(force={POKOPIA}, only={POKOPIA})
        self.assertEqual([e.title_id for e, _, _ in summary.failed], [POKOPIA])
        self.assertEqual(summary.failed[0][0].reasons, ["forced", "new"])
        # The flag was consumed by the failed attempt: not forced again.
        plan, _ = self.run_due(only={POKOPIA})
        self.assertEqual(self.due(plan), [MKW])

    def test_the_report_lists_the_warnings_of_a_forced_build(self):
        self.mark()
        plan, summary = self.run_due(force={POKOPIA}, only={POKOPIA})
        report = summary.report.read_text()
        self.assertIn("Asked for", report)
        self.assertIn(t(force.KEY_FILES, damaged=2, files=3), report)  # the warning's text
        self.assertIn(t(force.KEY_FLAG), report)  # the --allow-damaged line


class QueueFlag(ForceHome):
    """The queue's one-shot force flag (queue.py): taken by the batch, it
    leaves the queue with the game asked for."""

    def test_take_consumes_the_flag(self):
        configs.write_json(self.paths.status, {"state": "building", "pid": os.getpid(), "games": []})
        self.assertTrue(queues.add(self.paths, [POKOPIA], force=True))
        self.assertEqual([(g["title_id"], g["force"]) for g in queues.read(self.paths)["games"]], [(POKOPIA, True)])
        asked = queues.take(self.paths, os.getpid())
        self.assertEqual([(a.title_id, a.force) for a in asked], [(POKOPIA, True)])
        # Consumed: nothing waits any more.
        self.assertEqual(queues.read(self.paths)["games"], [])
        self.assertFalse(self.paths.queue.exists())
        # Asked again without the flag: not forced.
        queues.add(self.paths, [POKOPIA])
        asked = queues.take(self.paths, os.getpid())
        self.assertEqual([(a.title_id, a.force) for a in asked], [(POKOPIA, False)])


if __name__ == "__main__":
    unittest.main()
