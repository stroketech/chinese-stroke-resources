import copy
import unittest
from html.parser import HTMLParser

import builders


VALID = {"sections": [{
    "id": "ai",
    "title": {"zh": "医疗人工智能", "en": "Healthcare AI"},
    "summary": {"zh": "安全 & 审阅", "en": "Safety < review"},
    "checks": [{"zh": "使用虚构数据", "en": "Use fictional data"}],
    "sources": [{
        "label": {"zh": "官方来源", "en": "Official source"},
        "url": "https://example.com/?a=1&b=2",
    }],
}]}


class Scan(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.id = []
        self.anchors = []
        self.script_count = 0
        self.feed(markup)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if "id" in attrs:
            self.id.append(attrs["id"])
        if tag == "a":
            self.anchors.append(attrs)
        if tag == "script" and (attrs.get("type") != "application/ld+json" or "src" in attrs):
            self.script_count += 1


class BuildersTests(unittest.TestCase):
    def test_english_and_chinese_are_distinct_and_reciprocal(self):
        sections = builders.validate(VALID)
        zh, en = [builders.render(sections, lang) for lang in ("zh", "en")]
        self.assertIn('<html lang="zh-CN">', zh)
        self.assertIn('<html lang="en">', en)
        self.assertIn('href="/en/builders/" lang="en"', zh)
        self.assertIn('href="/builders/" lang="zh-CN"', en)
        self.assertIn("医疗人工智能", zh)
        self.assertIn("Use fictional data", en)

    def test_index_anchors_resolve_and_html_is_escaped(self):
        markup = builders.render(builders.validate(VALID), "en")
        scan = Scan(markup)
        for link in scan.anchors:
            if link["href"].startswith("#"):
                self.assertEqual(scan.id.count(link["href"][1:]), 1)
        self.assertIn("Safety &lt; review", markup)
        self.assertIn("a=1&amp;b=2", markup)
        self.assertEqual(scan.script_count, 0)
        self.assertIn("noindex,follow", markup)

    def test_invalid_schema_and_url_fail_closed(self):
        for update in (
            lambda rows: rows.append(rows[0]),
            lambda rows: rows[0]["checks"][0].pop("en"),
            lambda rows: rows[0].update(id='"onload'),
            lambda rows: rows[0]["sources"][0].update(url="javascript:bad"),
            lambda rows: rows[0]["sources"][0].update(url="https://identity@example.com"),
        ):
            with self.subTest(update=update):
                payload = copy.deepcopy(VALID)
                update(payload["sections"])
                with self.assertRaises(ValueError):
                    builders.validate(payload)
