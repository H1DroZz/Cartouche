"""The build engines (cartouche_builder/engines.py): the registry, the table
of catalog/engines.json, the settings' engine, what a build records of it,
and the functions the build and the checks ask of an engine."""

import contextlib
import json
import tempfile
import unittest
from pathlib import Path

from cartouche_builder import config as configs
from cartouche_builder import engines
from cartouche_builder.paths import Paths
from cartouche_builder.state import Build, MacBuild, Store

from support import MKW, ODYSSEY, Home

ZELDA = "0400486024DEC000"
CATALOG = Path(__file__).resolve().parents[2] / "catalog" / "engines.json"


@contextlib.contextmanager
def another_engine():
    """A second engine in the registry, as a fork would join it: nothing
    but the registry names it."""
    engines.ENGINES["test-engine"] = engines.EngineSpec(
        id="test-engine",
        label="Test Engine",
        upstream_url="https://example.com/test.git",
        branch="fork",
        platforms=("ios",),
        work_dir_suffix="_test",
        output_suffix="-test",
        build_extra_args=["--test-flag"],
        supports_validate=False,
    )
    try:
        yield engines.ENGINES["test-engine"]
    finally:
        del engines.ENGINES["test-engine"]


class Registry(unittest.TestCase):
    def test_the_default_engine_is_nxnative_itself(self):
        self.assertEqual(engines.DEFAULT_ENGINE_ID, "nxnative")
        spec = engines.resolve("nxnative")
        self.assertEqual((spec.id, spec.label), ("nxnative", "nxnative"))
        self.assertEqual((spec.upstream_url, spec.branch), (configs.ENGINE_URL, configs.ENGINE_BRANCH))
        self.assertEqual(spec.platforms, ("ios", "mac"))
        self.assertEqual((spec.work_dir_suffix, spec.output_suffix, spec.build_extra_args), ("", "", []))
        self.assertTrue(spec.supports_validate)

    def test_an_unknown_engine_is_refused_with_a_clear_message(self):
        with self.assertRaises(engines.UnknownEngine) as caught:
            engines.resolve("gone")
        message = str(caught.exception)
        self.assertIn("gone", message)
        self.assertIn("nxnative", message)
        self.assertIn("kid-with-sword", message)  # registered engines are listed

    def test_list_engines_is_what_the_api_and_the_picker_list(self):
        listed = engines.list_engines()
        self.assertEqual([entry["id"] for entry in listed], ["nxnative", "kid-with-sword"])
        self.assertEqual(listed[0]["label"], "nxnative")
        self.assertEqual(listed[0]["platforms"], ["ios", "mac"])
        self.assertIs(listed[0]["supports_validate"], True)
        self.assertEqual(listed[1]["label"], "Kid with Sword")
        self.assertEqual(listed[1]["platforms"], ["ios"])

    def test_a_new_engine_joins_by_the_registry_alone(self):
        with another_engine() as spec:
            self.assertIs(engines.resolve("test-engine"), spec)
            self.assertEqual(engines.build_extra_args("test-engine"), ["--test-flag"])
            self.assertFalse(engines.supports_validate("test-engine"))
            self.assertEqual(engines.work_dir_suffix("test-engine"), "_test")
            self.assertEqual(engines.output_suffix("test-engine"), "-test")
            self.assertIn("test-engine", [entry["id"] for entry in engines.list_engines()])
            with self.assertRaises(engines.UnknownEngine):
                engines.resolve("gone")

    def test_the_default_engine_checks_out_where_nxnative_does(self):
        paths = Paths.default()
        self.assertEqual(engines.upstream_dir(paths, "nxnative"), paths.engine)
        with another_engine():
            self.assertEqual(engines.upstream_dir(paths, "test-engine"), paths.root / "upstreams" / "test-engine")


class Table(unittest.TestCase):
    def test_no_table_builds_every_game_with_the_default(self):
        self.assertEqual(engines.for_title_id(MKW, None).id, "nxnative")
        self.assertEqual(engines.for_title_id(MKW, engines.EngineTable()).id, "nxnative")

    def test_an_entry_names_its_engine(self):
        with another_engine():
            table = engines.EngineTable(games={ZELDA: "test-engine"})
            self.assertEqual(engines.for_title_id(ZELDA, table).id, "test-engine")
            self.assertEqual(engines.for_title_id(MKW, table).id, "nxnative")

    def test_an_unknown_engine_in_the_table_falls_back_with_a_warning(self):
        table = engines.EngineTable(games={ZELDA: "gone"})
        with self.assertLogs("cartouche_builder.engines", level="WARNING") as logs:
            spec = engines.for_title_id(ZELDA, table)
        self.assertEqual(spec.id, "nxnative")
        self.assertIn(ZELDA, logs.output[0])
        self.assertIn("gone", logs.output[0])

    def test_an_unknown_default_falls_back_to_nxnative(self):
        table = engines.EngineTable(default="gone", games={MKW: "gone"})
        with self.assertLogs("cartouche_builder.engines", level="WARNING"):
            self.assertEqual(engines.for_title_id(MKW, table).id, "nxnative")

    def test_from_json_reads_the_catalog_file(self):
        table = engines.EngineTable.from_json(json.loads(CATALOG.read_text(encoding="utf-8")))
        self.assertEqual(table.default, "nxnative")
        self.assertEqual(table.games, {ZELDA: "kid-with-sword"})

    def test_a_broken_table_is_left_out_with_warnings_never_an_error(self):
        data = {"schema": 1, "default": "nxnative", "games": [
            {"titleId": "short", "engine": "nxnative"},
            {"titleId": MKW, "engine": 3},
            "junk",
            {"titleId": ODYSSEY, "engine": "nxnative"},
        ]}
        with self.assertLogs("cartouche_builder.engines", level="WARNING") as logs:
            table = engines.EngineTable.from_json(data)
        self.assertEqual(table.games, {ODYSSEY: "nxnative"})
        self.assertGreaterEqual(len(logs.output), 3)
        for broken in ([1, 2], {"schema": 9}, {"schema": 1, "default": 7, "games": []}):
            with self.assertLogs("cartouche_builder.engines", level="WARNING"):
                self.assertEqual(engines.EngineTable.from_json(broken).games, {})

    def test_load_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "engines.json"
            self.assertEqual(engines.load_table(path).games, {})  # no file: the default, as before
            path.write_text(json.dumps({"schema": 1, "default": "nxnative", "games": [{"titleId": MKW, "engine": "nxnative"}]}), encoding="utf-8")
            self.assertEqual(engines.load_table(path).games, {MKW: "nxnative"})
            path.write_text("junk", encoding="utf-8")
            with self.assertLogs("cartouche_builder.engines", level="WARNING"):
                self.assertEqual(engines.load_table(path).games, {})


class ResolveFor(unittest.TestCase):
    def test_auto_follows_the_table_then_the_default(self):
        config = configs.Config()
        self.assertEqual(engines.resolve_for(MKW, config, None), "nxnative")
        table = engines.EngineTable(games={ZELDA: "nxnative"})
        self.assertEqual(engines.resolve_for(ZELDA, config, table), "nxnative")
        self.assertEqual(engines.resolve_for(MKW, config, table), "nxnative")
        self.assertEqual(engines.resolve_for(ZELDA, config, engines.EngineTable(games={ZELDA: "kid-with-sword"})), "kid-with-sword")
        with self.assertLogs("cartouche_builder.engines", level="WARNING"):
            self.assertEqual(engines.resolve_for(ZELDA, config, engines.EngineTable(games={ZELDA: "gone"})), "nxnative")

    def test_an_explicit_engine_wins_over_the_table(self):
        with another_engine():
            config = configs.Config(engine="test-engine")
            table = engines.EngineTable(games={MKW: "nxnative"})
            self.assertEqual(engines.resolve_for(MKW, config, table), "test-engine")

    def test_without_a_table_and_auto_the_build_stays_the_same(self):
        # The default engine, with no extra arguments and no suffixes: the
        # same build command, folders and outputs as before engines existed.
        config = configs.Config()
        engine_id = engines.resolve_for(MKW, config, None)
        self.assertEqual(engine_id, "nxnative")
        self.assertEqual(engines.build_extra_args(engine_id), [])
        self.assertEqual(engines.work_dir_suffix(engine_id), "")
        self.assertEqual(engines.output_suffix(engine_id), "")
        self.assertTrue(engines.supports_validate(engine_id))


class Setting(Home):
    def test_auto_by_default_and_only_auto_or_a_known_engine(self):
        config = configs.Config()
        config.validate()
        self.assertEqual(config.engine, "auto")
        configs.Config(engine="nxnative").validate()
        configs.Config(engine="kid-with-sword").validate()
        with self.assertRaises(ValueError) as caught:
            configs.Config(engine="gone").validate()
        self.assertIn("gone", str(caught.exception))
        self.assertIn("nxnative", str(caught.exception))

    def test_an_empty_engine_is_auto(self):
        config = configs.Config(engine="  ")
        config.validate()
        self.assertEqual(config.engine, "auto")

    def test_a_version_2_file_gets_auto_and_the_current_version(self):
        paths = Paths.default()
        paths.config.parent.mkdir(parents=True, exist_ok=True)
        paths.config.write_text(json.dumps({"sources": "/s", "games": "/g", "jobs": 2, "version": 2}), encoding="utf-8")
        config = configs.load(paths)
        self.assertEqual((config.version, config.engine, config.jobs), (configs.VERSION, "auto", 2))
        saved = json.loads(paths.config.read_text(encoding="utf-8"))
        self.assertEqual((saved["version"], saved["engine"]), (configs.VERSION, "auto"))

    def test_a_file_of_the_version_that_added_the_engine_keeps_it(self):
        paths = Paths.default()
        paths.config.parent.mkdir(parents=True, exist_ok=True)
        paths.config.write_text(json.dumps({"sources": "/s", "games": "/g", "engine": "nxnative", "version": configs.VERSION - 1}), encoding="utf-8")
        config = configs.load(paths)
        self.assertEqual((config.version, config.engine), (configs.VERSION, "nxnative"))
        self.assertFalse(configs.migrate(config))

    def test_a_hand_edited_unknown_engine_keeps_the_folders_and_gets_auto(self):
        paths = Paths.default()
        paths.config.parent.mkdir(parents=True, exist_ok=True)
        paths.config.write_text(json.dumps({"sources": "/s", "games": "/g", "engine": "nope", "version": configs.VERSION - 1}), encoding="utf-8")
        config = configs.load(paths)
        self.assertEqual((config.sources, config.games, config.engine, config.version), ("/s", "/g", "auto", configs.VERSION))

    def test_migrate_brings_an_older_config_up(self):
        config = configs.Config(version=2, engine="")
        self.assertTrue(configs.migrate(config))
        self.assertEqual((config.version, config.engine), (configs.VERSION, "auto"))
        self.assertFalse(configs.migrate(config))
        taken_over = configs.Config(version=1, sources="/s", games="/g", engine="nxnative")
        self.assertTrue(configs.migrate(taken_over, taken_over=True))
        self.assertEqual((taken_over.version, taken_over.engine, taken_over.sources), (configs.VERSION, "auto", ""))


class BuildEngine(Home):
    def test_the_default_is_nxnative_and_the_round_trip_keeps_it(self):
        when = "2026-11-09T00:00:00+00:00"
        self.assertEqual(Build(commit="a" * 12, built_at=when).engine, "nxnative")
        self.assertEqual(MacBuild(commit="a" * 12, built_at=when).engine, "nxnative")
        store = Store(Paths.default())
        store.built(MKW, Build(commit="a" * 12, built_at=when, ipa="A.ipa"))
        self.assertEqual(store.get(MKW).build.engine, "nxnative")
        # A record from before builds said their engine: no field, nxnative.
        store.path(MKW).write_text(json.dumps({"title_id": MKW, "build": {"commit": "b" * 12, "built_at": when}}), encoding="utf-8")
        self.assertEqual(store.get(MKW).build.engine, "nxnative")
        # One built with another engine keeps it.
        store.built(MKW, Build(commit="c" * 12, built_at=when, ipa="A.ipa", engine="kid-with-sword"))
        self.assertEqual(store.get(MKW).build.engine, "kid-with-sword")
        self.assertEqual(json.loads(store.path(MKW).read_text(encoding="utf-8"))["build"]["engine"], "kid-with-sword")


if __name__ == "__main__":
    unittest.main()
