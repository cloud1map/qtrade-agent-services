import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples/python"))
from check_fields import REQUIRED, ROWS, check


class Fields(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(ROWS.keys(), REQUIRED.keys())
        for name, row in ROWS.items():
            body = row["exampleBody"]
            self.assertEqual(check(name, body)["unknownCount"], 0)
            self.assertEqual(check(name, body)["missing"], [])
            self.assertEqual(check(name, {k: body[k] for k in REQUIRED[name]})["missing"], [])
            for key in REQUIRED[name]:
                self.assertEqual(check(name, {**body, key: None})["missing"], [key])

    def test_input(self):
        self.assertEqual(check("preflight", {"chain": "base", "from": " "})["missing"], ["from"])
        self.assertNotIn("secret", str(check("preflight", {"secret": "secret"})))
        self.assertIn("error", check("preflight", []))
        self.assertIn("error", check("invalid", {}))
