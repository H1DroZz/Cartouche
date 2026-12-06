"""engines_catalog.py on tables as catalog/engines.json's schema has them."""

import json
import logging
import tempfile
import unittest
from pathlib import Path

import engines_catalog

CATALOG = Path(__file__).resolve().parents[1] / "engines.json"
ZELDA = "0400486024DEC000"
MKW = "0400C3F00006E000"


def table(**kwargs) -> dict:
    data = {"schema": 1, "default": "nxnative", "games": []}
    data.update(kwargs)
    return data


class Validate(unittest.TestCase):
    def test_a_table_loads(self):
        found = engines_catalog.validate(table(games=[{"titleId": ZELDA, "engine": "kid-with-sword"}]))
        self.assertEqual((found.default, found.games), ("nxnative", {ZELDA: "kid-with-sword"}))

    def test_the_repos_file_passes(self):
        found = engines_catalog.load(CATALOG)
        self.assertEqual(found.default, "nxnative")
        self.assertTrue(all(len(title_id) == 16 for title_id in found.games))

    def test_what_the_schema_refuses(self):
        bad = [
            "not an object",
            table(schema=2),
            table(extra=1),
            table(default="NXNATIVE"),
            table(default=1),
            table(games={}),
            table(games=["0400486024DEC000"]),
            table(games=[{"titleId": ZELDA}]),
            table(games=[{"titleId": ZELDA, "engine": "kid-with-sword", "note": "x"}]),
            table(games=[{"titleId": ZELDA[:15], "engine": "nxnative"}]),
            table(games=[{"titleId": ZELDA.lower(), "engine": "nxnative"}]),
            table(games=[{"titleId": ZELDA, "engine": "Kid With Sword"}]),
            table(games=[{"titleId": ZELDA, "engine": "nxnative"}, {"titleId": ZELDA, "engine": "nxnative"}]),
        ]
        for data in bad:
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    engines_catalog.validate(data)

    def test_load_reads_the_file_and_refuses_a_missing_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "engines.json"
            path.write_text(json.dumps(table(games=[{"titleId": MKW, "engine": "nxnative"}])), encoding="utf-8")
            self.assertEqual(engines_catalog.load(path).games, {MKW: "nxnative"})
            with self.assertRaises(OSError):
                engines_catalog.load(Path(tmp) / "no-such-file.json")

    def test_main_checks_a_file(self):
        import sys
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "engines.json"
            path.write_text(json.dumps(table()), encoding="utf-8")
            with mock.patch.object(sys, "argv", ["engines_catalog.py", str(path)]):
                self.assertEqual(engines_catalog.main(), 0)
            path.write_text("junk", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["engines_catalog.py", str(path)]):
                self.assertEqual(engines_catalog.main(), 1)


if __name__ == "__main__":
    unittest.main()
