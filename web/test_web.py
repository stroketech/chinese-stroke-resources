"""Local structural smoke tests, standard library only."""
import html
import json
import unittest
from html.parser import HTMLParser
import build

class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.source_count = 0
        self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag == "article" and a.get("class") == "source": self.source_count += 1
        if tag == "a": self.links.append(a.get("href",""))

class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.rows = json.loads((build.ROOT/"catalog/sources.json").read_text())
    def test_locales_and_source_ids(self):
        for path,lang in (("index.html","zh-CN"),("en/index.html","en")):
            markup = (build.OUT/path).read_text()
            audit = Audit()
            audit.feed(markup)
            self.assertIn(f'<html lang="{lang}">',markup)
            self.assertEqual(audit.source_count,len(self.rows))
            self.assertEqual(len(audit.ids),len(set(audit.ids)))
            self.assertTrue(all(row["id"] in audit.ids for row in self.rows))
            self.assertTrue(all(link[1:] in audit.ids for link in audit.links if link.startswith("#")))
            self.assertIn('name="viewport"',markup)
            self.assertIn('hreflang="zh-CN"',markup)
            self.assertIn('hreflang="en"',markup)
            self.assertIn("120",markup)
    def test_export_parity(self):
        self.assertEqual(json.loads((build.OUT/"data/sources.json").read_text()),self.rows)
        self.assertIn("Disallow: /",(build.OUT/"robots.txt").read_text())
    def test_escape_and_validation(self):
        row = dict(self.rows[0], title_zh='<script>alert(1)</script>')
        markup = build.source_card(row,"zh")
        self.assertNotIn("<script>",markup)
        self.assertIn(html.escape(row["title_zh"]),markup)
        with self.assertRaises(ValueError): build.validate([self.rows[0],self.rows[0]])
        with self.assertRaises(ValueError): build.validate([dict(self.rows[0],url="javascript:alert(1)")])
if __name__ == "__main__":
    unittest.main()
