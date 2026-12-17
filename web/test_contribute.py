from html.parser import HTMLParser
import json
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import contribute


class ScriptAudit(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.executable = []
        self.feed(html)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "script" and (attrs.get("type") != "application/ld+json" or "src" in attrs):
            self.executable.append(attrs)


class ContributionTests(unittest.TestCase):
    def test_role_hubs_are_localized_and_privacy_first(self):
        for lang, own, other in (("zh", "/contribute/", "/en/contribute/"), ("en", "/en/contribute/", "/contribute/")):
            s = contribute.render(lang)
            self.assertEqual(s.count('class="contribute-role"'), 6)
            self.assertIn(f'rel="canonical" href="{contribute.DOMAIN}{own}"', s)
            self.assertIn(f'href="{other}"', s)
            self.assertIn("public-resource-template.md", s)
            self.assertNotIn("<form", s)
            self.assertEqual(ScriptAudit(s).executable, [])
            warning = contribute.WARNING_EN if lang == "en" else contribute.WARNING_ZH
            self.assertLess(s.index(warning), s.index("/issues/new"))

    def test_correction_keeps_source_id_permalink_and_privacy_warning(self):
        page = "https://china.stroke.tools/en/#public-resource-1"
        u = urlsplit(contribute.correction({"id":"public-resource-1","url":"https://example.org/guide"},page))
        q = parse_qs(u.query)
        self.assertEqual(u.hostname,"github.com")
        self.assertEqual(q["template"],["source-or-correction.md"])
        self.assertIn(page,q["body"][0])
        self.assertIn("public-resource-1",q["body"][0])
        self.assertIn("Do not include personal or patient information",q["body"][0])

    def test_snapshot_uses_real_numeric_issue_shape_and_explicit_date(self):
        snap=json.loads((Path(contribute.__file__).parent/"contribution-tasks.json").read_text())
        self.assertRegex(snap["checked"], r"^20[0-9]{2}-[0-9]{2}-[0-9]{2}$")
        ids=[v["number"] for v in snap["open_tasks"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(all(isinstance(n,int) and n>0 for n in ids))


if __name__ == "__main__":
    unittest.main()
