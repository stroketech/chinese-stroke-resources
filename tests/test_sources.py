import json
import unittest
from tools.find_sources import CATALOG, find, validate

class SourceTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(CATALOG.read_text(encoding="utf-8"))

    def test_catalog(self):
        self.assertEqual(validate(self.rows), self.rows)

    def test_joined_chinese_terms(self):
        ids = {r["id"] for r in find(self.rows, "深圳", "hospital")}
        self.assertIn("shenzhen-ems", ids)
        self.assertNotIn("shenzhen-homebeds", ids)

    def test_english_query(self):
        ids = {r["id"] for r in find(self.rows, "stroke 120", "awareness")}
        self.assertIn("nhc-stroke120", ids)

    def test_empty_result_not_fabricated(self):
        self.assertEqual(find(self.rows, "zz_no_such_resource"), [])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            validate(self.rows + [self.rows[0]])

    def test_non_https_rejected(self):
        with self.assertRaises(ValueError):
            validate([dict(self.rows[0], url="http://example.org/")])
