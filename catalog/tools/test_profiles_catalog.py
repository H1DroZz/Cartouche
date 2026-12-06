"""profiles_catalog.py on tables as catalog/schema/profiles.schema.json says,
and on the ones it refuses."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

import profiles_catalog

PROFILES = Path(__file__).resolve().parents[1] / "profiles.json"

GOOD = {
    "schema": 1,
    "default": "nxnative",
    "profiles": [{"id": "performance", "label": "Performance"}],
    "games": [{"titleId": "010040801A4C8000", "profile": "performance"}],
}


def changed(**over: object) -> dict:
    data = json.loads(json.dumps(GOOD))
    data.update(over)
    return data


class ProblemsTest(unittest.TestCase):
    def test_the_shipped_file_passes(self):
        self.assertEqual([], profiles_catalog.problems(profiles_catalog.load(PROFILES)))

    def test_good_table_has_no_problem(self):
        self.assertEqual([], profiles_catalog.problems(GOOD))

    def test_bad_title_id_is_refused(self):
        for bad in ("010040801A4C800", "010040801A4C80000", "010040801a4c8000", "ZZ0040801A4C8000", 42):
            found = profiles_catalog.problems(changed(games=[{"titleId": bad, "profile": "performance"}]))
            self.assertTrue(any("titleId" in p for p in found), bad)

    def test_unknown_profile_is_refused(self):
        found = profiles_catalog.problems(changed(games=[{"titleId": "010040801A4C8000", "profile": "turbo"}]))
        self.assertEqual(["games[0].profile: 'turbo' is not \"nxnative\" or a listed profile id (performance)"], found)

    def test_nxnative_is_a_known_profile(self):
        self.assertEqual([], profiles_catalog.problems(changed(games=[{"titleId": "010040801A4C8000", "profile": "nxnative"}])))

    def test_unknown_default_is_refused(self):
        found = profiles_catalog.problems(changed(default="turbo"))
        self.assertTrue(any(p.startswith("default:") for p in found), found)

    def test_default_may_be_a_listed_profile(self):
        self.assertEqual([], profiles_catalog.problems(changed(default="performance")))

    def test_duplicates_are_refused(self):
        games = [{"titleId": "010040801A4C8000", "profile": "performance"}] * 2
        found = profiles_catalog.problems(changed(games=games))
        self.assertTrue(any("already listed" in p for p in found), found)
        profiles = [{"id": "performance", "label": "Performance"}] * 2
        found = profiles_catalog.problems(changed(profiles=profiles))
        self.assertTrue(any("already listed" in p for p in found), found)

    def test_schema_version_and_keys_are_refused(self):
        self.assertTrue(any(p.startswith("schema:") for p in profiles_catalog.problems(changed(schema=2))))
        self.assertTrue(any("unknown key" in p for p in profiles_catalog.problems(changed(extra=1))))
        self.assertTrue(any("missing key" in p for p in profiles_catalog.problems({"schema": 1})))
        self.assertTrue(any("not a JSON object" in p for p in profiles_catalog.problems([GOOD])))
        self.assertTrue(any("not a non-empty list" in p for p in profiles_catalog.problems(changed(profiles=[]))))
        self.assertTrue(any("not a list" in p for p in profiles_catalog.problems(changed(games={}))))

    def test_bad_profile_entry_is_refused(self):
        for spec in ({"id": "Performance", "label": "Performance"}, {"id": "performance"}, {"id": "performance", "label": ""}):
            found = profiles_catalog.problems(changed(profiles=[spec]))
            self.assertTrue(found, spec)


class LoadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "profiles.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_load_returns_the_table(self):
        self.assertEqual(GOOD, profiles_catalog.load(self.write(GOOD)))

    def test_load_names_every_problem(self):
        path = self.write(changed(schema=2, games=[{"titleId": "nope", "profile": "turbo"}]))
        with self.assertRaises(profiles_catalog.CatalogError) as caught:
            profiles_catalog.load(path)
        message = str(caught.exception)
        self.assertIn("schema: 2", message)
        self.assertIn("titleId: 'nope'", message)
        self.assertIn("'turbo'", message)

    def test_unreadable_file_is_refused(self):
        path = self.root / "profiles.json"
        path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(profiles_catalog.CatalogError):
            profiles_catalog.load(path)

    def test_main_checks_the_shipped_file(self):
        self.assertEqual(0, profiles_catalog.main([str(PROFILES)]))
        bad = self.write(changed(games=[{"titleId": "nope", "profile": "performance"}]))
        with redirect_stderr(io.StringIO()) as stderr:
            self.assertEqual(1, profiles_catalog.main([str(bad)]))
        self.assertIn("titleId", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
