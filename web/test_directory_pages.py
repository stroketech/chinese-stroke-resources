"""Directory page contracts without network or browser dependencies."""
import html
import json
from pathlib import Path
import re
import unittest
from organizations import collect, detail, listing, shell

ROOT = Path(__file__).resolve().parents[1]


class DirectoryPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = collect(json.loads((ROOT / "catalog/sources.json").read_text(encoding="utf-8")))
        cls.past = next(r for r in cls.records if r["directory"]["status"] == "historical")

    @staticmethod
    def schema(doc):
        return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', doc).group(1))

    def test_facet_and_coverage_controls_are_bilingual_and_static_cards_remain(self):
        for lang in ("zh", "en"):
            with self.subTest(lang=lang):
                title, body = listing(self.records, lang)
                doc = shell(lang, title, body, listing=True)
                self.assertEqual(doc.count("data-facet="), 8)
                self.assertEqual(doc.count("<meter"), 31)
                self.assertEqual(doc.count('class="source org-record"'), len(self.records))
                self.assertIn('id="org-filters" hidden', doc)
                self.assertIn('aria-describedby="org-query-help"', doc)
                self.assertLess(doc.index("search.js"), doc.index("organizations.js"))
                self.assertEqual(self.schema(doc)["@type"], "CollectionPage")
                self.assertNotIn("action=", doc)

    def test_historical_detail_has_source_metadata_and_stays_noindex(self):
        for lang in ("zh", "en"):
            with self.subTest(lang=lang):
                title, body = detail(self.past, lang)
                doc = shell(lang, title, body, self.past["id"] + "/", source=self.past)
                self.assertIn('content="noindex,follow"', doc)
                self.assertEqual(self.schema(doc)["citation"], self.past["url"])
                self.assertEqual(self.schema(doc)["@type"], "WebPage")
                self.assertIn(html.escape(self.past["url"], quote=True), doc)
                self.assertIn('property="og:description"', doc)
                self.assertNotIn("Apply now", doc)

    def test_schema_does_not_turn_title_into_a_script_end(self):
        doc = shell("en", "</script><not-data>", "", listing=True)
        self.assertEqual(doc.count("</script>"), 4)
        self.assertNotIn("<not-data>", doc)
        self.assertIn('src="/assets/preferences.js"', doc)
        self.assertEqual(self.schema(doc)["name"], "</script><not-data>")


if __name__ == "__main__":
    unittest.main()
