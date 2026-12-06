"""The "Kid with Sword" engine (cartouche_builder/engines.py): its registry
entry, the catalog's table entry for it, the platforms it builds, and that
its checkout and outputs stay apart from nxnative's."""

import sys
import unittest
from pathlib import Path

from cartouche_builder import engines
from cartouche_builder.paths import Paths

from support import MKW

ZELDA = "0400486024DEC000"  # The Legend of Zelda: Ocarina of Time (Switch 2)
REPO = Path(__file__).resolve().parents[2]
CATALOG = REPO / "catalog" / "engines.json"
sys.path.insert(0, str(REPO / "catalog" / "tools"))
import engines_catalog  # noqa: E402  (the catalog's tool, beside its tests)


class Registry(unittest.TestCase):
    def test_kid_with_sword_is_registered(self):
        spec = engines.resolve("kid-with-sword")
        self.assertIs(spec, engines.ENGINES["kid-with-sword"])
        self.assertEqual(spec.label, "Kid with Sword")
        self.assertEqual(spec.upstream_url, "https://github.com/cheemu21/kid-with-sword-remake.git")
        self.assertEqual(spec.branch, "L")
        self.assertEqual(spec.platforms, ("ios",))
        self.assertEqual((spec.work_dir_suffix, spec.output_suffix), ("kidwithsword", "Kid with Sword"))
        self.assertTrue(spec.work_dir_suffix)
        self.assertTrue(spec.output_suffix)
        self.assertEqual(spec.build_extra_args, [])
        self.assertTrue(spec.supports_validate)
        listed = {entry["id"]: entry for entry in engines.list_engines()}
        self.assertEqual(listed["kid-with-sword"]["platforms"], ["ios"])

    def test_an_unknown_engine_is_refused_with_a_clear_message(self):
        with self.assertRaises(engines.UnknownEngine) as caught:
            engines.resolve("inconnu")
        message = str(caught.exception)
        self.assertIn("inconnu", message)
        self.assertIn("nxnative", message)
        self.assertIn("kid-with-sword", message)


class Catalog(unittest.TestCase):
    def test_the_table_sends_zelda_to_kid_with_sword_and_the_rest_to_the_default(self):
        table = engines.load_table(CATALOG)
        self.assertEqual(table.default, "nxnative")
        self.assertEqual(table.games, {ZELDA: "kid-with-sword"})
        self.assertEqual(engines.for_title_id(ZELDA, table).id, "kid-with-sword")
        self.assertEqual(engines.for_title_id(MKW, table).id, "nxnative")
        self.assertEqual(engines.for_title_id(MKW, None).id, "nxnative")

    def test_the_catalog_passes_the_tool_with_the_registry_known(self):
        found = engines_catalog.load(CATALOG, known=set(engines.ENGINES))
        self.assertEqual((found.default, found.games), ("nxnative", {ZELDA: "kid-with-sword"}))


class Platforms(unittest.TestCase):
    def test_kid_with_sword_builds_ios_only(self):
        self.assertTrue(engines.supports_platform("kid-with-sword", "ios"))
        self.assertFalse(engines.supports_platform("kid-with-sword", "mac"))
        self.assertTrue(engines.supports_platform("nxnative", "ios"))
        self.assertTrue(engines.supports_platform("nxnative", "mac"))
        with self.assertRaises(engines.UnknownEngine):
            engines.supports_platform("inconnu", "ios")


class FoldersAndOutputs(unittest.TestCase):
    def test_its_checkout_and_suffixes_stay_apart_from_nxnatives(self):
        paths = Paths.default()
        self.assertEqual(engines.upstream_dir(paths, "nxnative"), paths.engine)
        self.assertEqual(engines.upstream_dir(paths, "kid-with-sword"), paths.root / "upstreams" / "kid-with-sword")
        self.assertNotEqual(engines.upstream_dir(paths, "kid-with-sword"), engines.upstream_dir(paths, "nxnative"))
        self.assertEqual(engines.build_extra_args("kid-with-sword"), [])
        self.assertNotEqual(engines.work_dir_suffix("kid-with-sword"), engines.work_dir_suffix("nxnative"))
        self.assertNotEqual(engines.output_suffix("kid-with-sword"), engines.output_suffix("nxnative"))


if __name__ == "__main__":
    unittest.main()
