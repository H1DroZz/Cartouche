"""Performance profiles per game (profiles.py): the table of
catalog/profiles.json read leniently, the explicit fallback to the default
profile "nxnative" (no overlay), and the DM_GAMES_DIR / DM_GAMES_FIRST the
build environment is composed with — as nxnative's build script takes them
(scripts/build_ipa_from_nsp.py)."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from cartouche_builder import profiles

TID = "010040801A4C8000"
OTHER = "0100000000010000"

TABLE = {
    "schema": 1,
    "default": "nxnative",
    "profiles": [{"id": "performance", "label": "Performance"}],
    "games": [{"titleId": TID, "profile": "performance"}],
}


class ProfilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = self.root / "catalog"
        (self.catalog / "profiles" / "performance" / TID).mkdir(parents=True)
        (self.catalog / "profiles" / "performance" / TID / "game.tsv").write_text("title_id\t%s\n" % TID, encoding="utf-8")
        self.table_file = self.catalog / "profiles.json"
        self.table_file.write_text(json.dumps(TABLE), encoding="utf-8")
        self.table = profiles.load_table(self.table_file)

    def tearDown(self):
        self.tmp.cleanup()

    def write_table(self, data: object) -> Path:
        path = self.root / "other.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    # ---- load_table --------------------------------------------------------

    def test_no_file_is_the_default_table(self):
        table = profiles.load_table([self.root / "missing.json"])
        self.assertEqual(profiles.DEFAULT_PROFILE, table.default)
        self.assertEqual({}, table.games)
        self.assertIsNone(table.source)

    def test_first_existing_path_wins(self):
        table = profiles.load_table([self.root / "missing.json", self.table_file])
        self.assertEqual({TID: "performance"}, table.games)
        self.assertEqual(self.table_file, table.source)

    def test_unparsable_file_is_empty_not_an_error(self):
        bad = self.root / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        table = profiles.load_table(bad)
        self.assertEqual({}, table.games)
        self.assertEqual(profiles.DEFAULT_PROFILE, profiles.resolve_for(TID, table))

    def test_wrong_schema_is_left_out(self):
        table = profiles.load_table(self.write_table({**TABLE, "schema": 2}))
        self.assertEqual({}, table.games)

    # ---- resolve_for: the explicit fallback --------------------------------

    def test_listed_game_gets_its_profile(self):
        self.assertEqual("performance", profiles.resolve_for(TID, self.table))
        self.assertEqual("performance", profiles.resolve_for(TID.lower(), self.table))

    def test_unknown_game_gets_the_default(self):
        self.assertEqual("nxnative", profiles.resolve_for(OTHER, self.table))
        self.assertEqual("nxnative", profiles.resolve_for("", self.table))

    def test_unknown_profile_falls_back_with_a_clear_message(self):
        table = profiles.load_table(self.write_table({
            "schema": 1, "default": "nxnative",
            "profiles": [{"id": "performance", "label": "Performance"}],
            "games": [{"titleId": TID, "profile": "turbo"}],
        }))
        self.assertEqual("nxnative", profiles.resolve_for(TID, table))
        self.assertEqual("nxnative", table.games.get(TID, "nxnative"))
        described = profiles.describe(TID, table)
        self.assertEqual("nxnative", described["profile"])
        self.assertIsNotNone(described["warning"])
        self.assertIn("turbo", described["warning"])
        self.assertIn("nxnative", described["warning"])

    def test_malformed_title_id_is_left_out(self):
        table = profiles.load_table(self.write_table({
            "schema": 1, "default": "nxnative", "profiles": [],
            "games": [{"titleId": "not-a-title-id", "profile": "performance"}],
        }))
        self.assertEqual({}, table.games)
        self.assertEqual("nxnative", profiles.resolve_for("not-a-title-id", table))

    # ---- list_profiles -----------------------------------------------------

    def test_list_profiles_offers_the_default_first(self):
        listed = profiles.list_profiles(self.table)
        self.assertEqual([{"id": "nxnative", "label": "nxnative", "default": True},
                          {"id": "performance", "label": "Performance", "default": False}], listed)

    def test_list_profiles_without_a_table_reads_the_default_one(self):
        self.assertEqual([{"id": "nxnative", "label": "nxnative", "default": True}],
                         profiles.list_profiles(profiles.ProfileTable()))

    # ---- overlay_dirs / overlay_applies ------------------------------------

    def test_overlay_dirs_of_a_profile(self):
        self.assertEqual([self.catalog / "profiles" / "performance"],
                         profiles.overlay_dirs("performance", self.catalog / "profiles"))

    def test_overlay_dirs_of_the_default_is_empty(self):
        self.assertEqual([], profiles.overlay_dirs("nxnative", self.catalog / "profiles"))

    def test_overlay_dirs_of_a_missing_folder_is_empty(self):
        self.assertEqual([], profiles.overlay_dirs("absent", self.catalog / "profiles"))

    def test_overlay_applies_only_when_the_title_id_matches(self):
        root = self.catalog / "profiles"
        self.assertTrue(profiles.overlay_applies("performance", TID, root))
        self.assertFalse(profiles.overlay_applies("performance", OTHER, root))
        self.assertFalse(profiles.overlay_applies("nxnative", TID, root))

    # ---- build_env ---------------------------------------------------------

    def test_build_env_composes_the_overlay_first(self):
        env = profiles.build_env("performance", {}, self.catalog / "profiles")
        self.assertEqual(str(self.catalog / "profiles" / "performance"), env["DM_GAMES_DIR"])
        self.assertEqual("1", env["DM_GAMES_FIRST"])

    def test_build_env_preserves_an_existing_dm_games_dir(self):
        env = profiles.build_env("performance", {"DM_GAMES_DIR": "/other" + os.pathsep + str(self.catalog / "profiles" / "performance")},
                                 self.catalog / "profiles")
        self.assertEqual(str(self.catalog / "profiles" / "performance") + os.pathsep + "/other", env["DM_GAMES_DIR"])
        self.assertEqual("1", env["DM_GAMES_FIRST"])

    def test_build_env_of_the_default_changes_nothing(self):
        base = {"PATH": "/bin"}
        env = profiles.build_env("nxnative", base, self.catalog / "profiles")
        self.assertEqual(base, env)
        self.assertNotIn("DM_GAMES_DIR", env)
        self.assertNotIn("DM_GAMES_FIRST", env)

    def test_build_env_of_the_default_keeps_an_existing_dm_games_dir(self):
        base = {"DM_GAMES_DIR": "/other"}
        self.assertEqual(base, profiles.build_env("nxnative", base, self.catalog / "profiles"))

    def test_build_env_does_not_change_the_base(self):
        base = {"DM_GAMES_DIR": "/other"}
        profiles.build_env("performance", base, self.catalog / "profiles")
        self.assertEqual({"DM_GAMES_DIR": "/other"}, base)

    # ---- describe ----------------------------------------------------------

    def test_describe_of_a_listed_game(self):
        described = profiles.describe(TID, self.table)
        self.assertEqual(TID, described["title_id"])
        self.assertEqual("performance", described["profile"])
        self.assertEqual("Performance", described["label"])
        self.assertFalse(described["default"])
        self.assertTrue(described["listed"])
        self.assertEqual(str(self.catalog / "profiles" / "performance"), described["overlay_dir"])
        self.assertTrue(described["overlay_applies"])
        self.assertIsNone(described["warning"])
        self.assertIsNone(described["note"])

    def test_describe_of_an_unknown_game(self):
        described = profiles.describe(OTHER, self.table)
        self.assertEqual("nxnative", described["profile"])
        self.assertTrue(described["default"])
        self.assertFalse(described["listed"])
        self.assertIsNone(described["overlay_dir"])
        self.assertFalse(described["overlay_applies"])

    def test_describe_notes_a_profile_without_the_game(self):
        (self.catalog / "profiles" / "performance" / TID / "game.tsv").unlink()
        described = profiles.describe(TID, self.table)
        self.assertEqual("performance", described["profile"])
        self.assertFalse(described["overlay_applies"])
        self.assertIsNotNone(described["note"])
        self.assertIn("performance", described["note"])

    def test_backward_compatible_without_a_table_file(self):
        empty = profiles.load_table([self.root / "missing.json"])
        root = self.catalog / "profiles"
        self.assertEqual("nxnative", profiles.resolve_for(TID, empty))
        self.assertEqual({}, profiles.build_env("nxnative", {}, root))
        self.assertEqual([{"id": "nxnative", "label": "nxnative", "default": True}], profiles.list_profiles(empty))


if __name__ == "__main__":
    unittest.main()
