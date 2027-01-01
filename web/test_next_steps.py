import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import build
import next_steps
from geography import province_ids

class Links(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.ids = []
        self.links = []
        self.scripts = []
        self.feed(markup)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href",""))
        if tag == "script" and attrs.get("type") != "application/ld+json":
            self.scripts.append(attrs)

class NextStepsTests(unittest.TestCase):
    def test_published_journeys_sources_geography_and_parity(self):
        source_rows = build.validate(json.loads((build.ROOT/"catalog/sources.json").read_text()))
        benefit_rows = json.loads((build.ROOT/"guides/benefits/local-pathways.json").read_text())["rows"]
        by_id = {r["id"]:r for r in source_rows}
        self.assertEqual(len(benefit_rows),len({r["id"] for r in benefit_rows}))
        for row in benefit_rows:
            self.assertTrue(all(key in by_id for key in row["sources"]))
        for _,_,ids,_,_ in next_steps.CITIES:
            for id in ids:
                self.assertEqual(province_ids(by_id[id]),("guangxi",))
        with TemporaryDirectory() as d:
            out = Path(d)
            urls = next_steps.build(out,source_rows,benefit_rows)
            self.assertEqual(len(urls),2)
            signatures = []
            for url in urls:
                path = urlsplit(url).path
                markup = (out/path.strip("/")/"index.html").read_text()
                parser = Links(markup)
                self.assertEqual(len(parser.ids),len(set(parser.ids)))
                self.assertTrue({a[1:] for a in parser.links if a.startswith("#")} <= set(parser.ids))
                self.assertEqual(parser.scripts,[{"defer":None,"src":"/assets/benefit-clock.js"}])
                self.assertIn("tel:120",parser.links)
                self.assertNotIn("<form",markup)
                self.assertIn('rel="canonical" href="'+url+'"',markup)
                self.assertIn('id="no-local-results"',markup)
                self.assertIn("2027",markup)
                self.assertTrue(set(next_steps.LOCAL) <= set(parser.ids))
                signatures.append(set(parser.ids))
                for _,_,ids,_,_ in next_steps.CITIES:
                    for id in ids:
                        self.assertIn(by_id[id]["url"], parser.links)
            self.assertEqual(*signatures)
