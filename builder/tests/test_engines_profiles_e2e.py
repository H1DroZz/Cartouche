"""The build engines and the performance profiles, end to end
(test_end_to_end.py's world and app): nxnative by default — the very command,
build folder and outputs it always had — and another engine of the registry
(kid-with-sword) from its own checkout beside the builder's folder, with its
own build folder, its Mac app built by nxnative; and a game's performance
profile, whose overlay folder reaches the build's environment (DM_GAMES_DIR
with DM_GAMES_FIRST) while a game with no entry keeps the default profile's
unchanged environment."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from cartouche_builder import config as configs

from test_end_to_end import EndToEnd
from world import DRIFT, LANTERN

# ---- The build engines and the performance profiles ------------------------------------------


class Engines(EndToEnd):
    """The two build paths, end to end: nxnative by default — the very command,
    build folder and outputs it always had — and another engine of the registry
    (kid-with-sword) from its own checkout beside the builder's folder, with its
    own build folder; an engine that builds no Mac app has the game's Mac app
    built by nxnative (batch.py, engines.supports_platform)."""

    def write_engine_table(self, games: dict[str, str]) -> Path:
        """catalog/engines.json in the catalog the app's engine reads (the
        engine folder's catalog/, profiles.catalog_root with the app's
        working folder)."""
        catalog = self.world.package / "catalog"
        catalog.mkdir(exist_ok=True)
        path = catalog / "engines.json"
        configs.write_json(path, {"schema": 1, "default": "nxnative",
                                  "games": [{"titleId": tid, "engine": engine} for tid, engine in games.items()]})
        return path

    def test_nxnative_by_default_builds_exactly_as_before(self):
        self.lantern()
        self.set_up()
        status = self.app.finish(self.app.build())
        self.built(status, LANTERN)
        inside = self.world.inside(LANTERN)
        args = inside["args"]
        # The command nxnative always got: its own script and checkout, the
        # plain build folder, no engine's extra arguments, never
        # --allow-damaged.
        self.assertEqual(args[0], str(self.world.home / "nxnative" / "scripts" / "build_ipa_from_nsp.py"))
        self.assertEqual(args[args.index("--work-dir") + 1], str(self.world.workspace / f"{LANTERN}_build"))
        self.assertNotIn("--allow-damaged", args)
        self.assertFalse((self.world.home / "upstreams").exists())
        library = self.app.library(update=True)
        game = self.app.game(LANTERN, library=library)
        self.assertEqual((game["engine"], game["build_profile"]), ("nxnative", "nxnative"))
        answer = self.app.api("engines")
        self.assertEqual(answer["default"], "nxnative")
        self.assertEqual({e["id"] for e in answer["engines"]}, {"nxnative", "kid-with-sword"})

    def test_kid_with_sword_builds_the_ipa_from_its_own_checkout_and_nxnative_the_mac_app(self):
        world = self.world
        self.lantern()
        self.set_up()
        self.write_engine_table({LANTERN: "kid-with-sword"})
        # Its checkout beside the builder's folder, as batch.py clones an
        # engine's repository there (engines.upstream_dir).
        kws = world.home / "upstreams" / "kid-with-sword"
        shutil.copytree(world.nxnative.folder, kws)
        library = self.app.library(update=True)
        self.assertEqual(self.app.game(LANTERN, library=library)["engine"], "kid-with-sword")
        status = self.app.finish(self.app.build())
        self.built(status, LANTERN)
        # The IPA: built by kid-with-sword's own script, in its own build
        # folder, never nxnative's.
        inside = world.inside(LANTERN)
        self.assertEqual(inside["args"][0], str(kws / "scripts" / "build_ipa_from_nsp.py"))
        self.assertEqual(inside["args"][inside["args"].index("--work-dir") + 1], str(world.workspace / f"{LANTERN}_buildkidwithsword"))
        self.assertFalse((world.workspace / f"{LANTERN}_build").exists())
        # The Mac app: kid-with-sword builds none (iOS only), so nxnative
        # builds it, from its own checkout, and the batch's log says so.
        mac = world.mac_inside(LANTERN)
        self.assertEqual(mac["args"][0], str(world.home / "nxnative" / "scripts" / "build_ipa_from_nsp.py"))
        self.assertIn("mac-app", mac["args"])
        self.assertIn('engine "kid-with-sword" builds no Mac app', self.app.log())


class Profiles(EndToEnd):
    """A game's performance profile, end to end: the overlay folder reaches
    the build's environment (DM_GAMES_DIR with DM_GAMES_FIRST, profiles.py's
    build_env), the app's choice is kept in the catalog's profiles.json, and a
    game with no entry is built with the default profile, its environment
    unchanged, exactly as before."""

    def write_profile_table(self, games: dict[str, str], overlays: tuple[str, ...] = ()) -> Path:
        """catalog/profiles.json with its overlay folders, in the catalog the
        app's engine reads (the engine folder's catalog/)."""
        catalog = self.world.package / "catalog"
        (catalog / "profiles" / "performance").mkdir(parents=True, exist_ok=True)
        configs.write_json(catalog / "profiles.json", {
            "schema": 1,
            "default": "nxnative",
            "profiles": [{"id": "performance", "label": "Performance"}],
            "games": [{"titleId": tid, "profile": pid} for tid, pid in games.items()],
        })
        for tid in overlays:
            folder = catalog / "profiles" / "performance" / tid
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copy(self.world.nxnative.folder / "dm" / "games" / tid / "game.tsv", folder / "game.tsv")
        return catalog

    def test_the_overlay_reaches_the_builds_environment_and_the_default_does_not(self):
        world = self.world
        self.lantern()
        self.drift()
        self.set_up()
        catalog = self.write_profile_table({LANTERN: "performance"}, overlays=(LANTERN,))
        overlay = catalog / "profiles" / "performance"
        answer = self.app.api("profiles", LANTERN)
        self.assertEqual((answer["profile"], answer["label"], answer["overlay_applies"]), ("performance", "Performance", True))
        self.assertEqual(answer["overlay_dir"], str(overlay))
        status = self.app.finish(self.app.build())
        self.built(status, LANTERN, DRIFT)
        # Paper Lantern's IPA and Mac app were built with the overlay first in
        # DM_GAMES_DIR.
        env = world.inside(LANTERN)["env"]
        self.assertEqual((env.get("DM_GAMES_DIR"), env.get("DM_GAMES_FIRST")), (str(overlay), "1"))
        self.assertEqual(world.mac_inside(LANTERN)["env"].get("DM_GAMES_DIR"), str(overlay))
        # Lumen Drift has no entry: the default profile, no overlay, the
        # environment as before.
        answer = self.app.api("profiles", DRIFT)
        self.assertEqual((answer["profile"], answer["default"], answer["overlay_applies"]), ("nxnative", True, False))
        self.assertNotIn("DM_GAMES_DIR", world.inside(DRIFT)["env"])
        self.assertNotIn("DM_GAMES_FIRST", world.inside(DRIFT)["env"])

    def test_a_choice_made_in_the_app_is_kept_in_the_catalogs_table(self):
        world = self.world
        self.lantern()
        self.drift()
        self.set_up()
        catalog = self.write_profile_table({})
        answer = self.app.api("profiles", "--set", DRIFT, "performance")
        self.assertEqual(answer["profile"], "performance")
        # Kept in profiles.json, so the next batches read it too; the overlay
        # holds no game.tsv for Lumen Drift, which the answer notes.
        kept = json.loads((catalog / "profiles.json").read_text())
        self.assertEqual(kept["games"], [{"titleId": DRIFT, "profile": "performance"}])
        answer = self.app.api("profiles", DRIFT)
        self.assertEqual((answer["profile"], answer["listed"], answer["overlay_applies"]), ("performance", True, False))
        self.assertIn("performance", answer["note"])
        status = self.app.finish(self.app.build())
        self.built(status, LANTERN, DRIFT)
        self.assertEqual(world.inside(DRIFT)["env"].get("DM_GAMES_DIR"), str(catalog / "profiles" / "performance"))


