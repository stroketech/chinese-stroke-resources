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
    def test_scan_first_directory(self):
        for lang in ("zh", "en"):
            for route in ({}, {"category": "rehab"}, {"province": "guangdong"},
                          {"province": "guangdong", "rows": []}):
                options = dict(route)
                rows = options.pop("rows", self.rows)
                document = build.render(rows, lang, **options)
                markers = ('id="query"', 'class="directory-browse"', 'id="provinces"',
                           'id="guides"', 'id="count"', 'id="empty"', 'class="source-grid"')
                positions = [document.index(marker) for marker in markers]
                self.assertEqual(positions, sorted(positions))
                self.assertEqual(document.count('<details class="browse-disclosure"'), 3)
                self.assertNotIn('<details class="browse-disclosure" open', document)
                self.assertIn('href="#provinces"', document)
                self.assertIn('href="#guides"', document)
                self.assertIn('<noscript>', document)
            for row in self.rows:
                card = build.source_card(row, lang)
                visible, details = card.split('<details class="source-details">')
                self.assertIn('aria-hidden="true"', visible)
                self.assertIn(build.esc(row["url"]), visible)
                self.assertIn(build.esc(row["scope_note"]), visible)
                self.assertNotIn('<time ', visible)
                self.assertIn(f'<time datetime="{row["checked"]}">', details)
                self.assertIn(f'href="#{row["id"]}"', details)

    def test_category_pages(self):
        sitemap = (build.OUT/"sitemap.xml").read_text()
        for lang in ("zh","en"):
            for category in build.CATS:
                expected = [r for r in self.rows if r["category"] == category]
                if not expected:
                    continue
                route = build.loc(lang, f"categories/{category}/")
                markup = (build.OUT / route.strip("/") / "index.html").read_text()
                audit = Audit()
                audit.feed(markup)
                self.assertEqual(audit.source_count, len(expected))
                self.assertTrue(all(row["id"] in audit.ids for row in expected))
                self.assertIn(f'rel="canonical" href="{build.DOMAIN}{route}"',markup)
                self.assertIn(f'hreflang="en" href="{build.DOMAIN}/en/categories/{category}/"',markup)
                self.assertEqual(build.DOMAIN+route in sitemap, len(expected)>=3)
                self.assertEqual('name="robots" content="noindex,follow"' in markup, len(expected)<3)
    def test_province_routes_and_export(self):
        from geography import PROVINCES, province_ids, read_ledger
        geography = json.loads((build.OUT/"data/geography.json").read_text())
        ledger = read_ledger(build.ROOT/"directory/coverage.md")
        self.assertEqual(len(geography["provinces"]),31)
        sitemap = (build.OUT/"sitemap.xml").read_text()
        for region in geography["provinces"]:
            key = region["id"]
            expected = [r["id"] for r in self.rows if key in province_ids(r)]
            self.assertEqual(region["source_ids"],expected)
            self.assertEqual(region["batch_named_records"],ledger[key]["batch_named_records"])
            self.assertEqual(region["coverage_status"],"incomplete")
            for lang in ("zh","en"):
                route = build.loc(lang,f"provinces/{key}/")
                markup = (build.OUT/route.strip("/")/"index.html").read_text()
                audit = Audit(); audit.feed(markup)
                self.assertEqual(audit.source_count,len(expected))
                self.assertTrue(all(id_ in audit.ids for id_ in expected))
                self.assertIn(f'rel="canonical" href="{build.DOMAIN}{route}"',markup)
                self.assertIn(f'hreflang="en" href="{build.DOMAIN}/en/provinces/{key}/"',markup)
                self.assertIn('name="robots" content="noindex,follow"',markup)
                self.assertNotIn(build.DOMAIN+route,sitemap)
        assigned = {id_ for region in geography["provinces"] for id_ in region["source_ids"]}
        national = set(geography["national_scope_source_ids"])
        other = set(geography["unassigned_or_other_scope_source_ids"])
        self.assertFalse(assigned & national or assigned & other or national & other)
        self.assertEqual(assigned | national | other,{r["id"] for r in self.rows})
        self.assertEqual(province_ids({"jurisdiction":"深圳 / Shenzhen"}),("guangdong",))
        for scope in ("香港 / Hong Kong","全国 / Mainland China","Hypothetical unknown"):
            self.assertEqual(province_ids({"jurisdiction":scope}),())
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
