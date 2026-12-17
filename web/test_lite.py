from html.parser import HTMLParser
import tempfile
import unittest
from pathlib import Path
from lite import make_lite,ROOT_BUDGET,CATEGORY_BUDGET

class ScriptAudit(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.executable = []
        self.feed(html)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "script" and (attrs.get("type") != "application/ld+json" or "src" in attrs):
            self.executable.append(attrs)


class LiteTests(unittest.TestCase):
    def test_small_bilingual_no_script_paths(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            make_lite(out, [dict(id="sample",category="rehab",title_zh="康复",title_en="Rehabilitation",jurisdiction="中国 / China",checked="2026-12-17",url="https://example.org/source")], {"rehab":("康复","Rehabilitation")})
            for prefix in ("","en"):
                root=out/prefix/"lite"
                for f,budget in [(root/"index.html",ROOT_BUDGET),(root/"rehab"/"index.html",CATEGORY_BUDGET)]:
                    s=f.read_text()
                    self.assertLessEqual(len(s.encode()),budget)
                    self.assertIn('noindex,follow',s)
                    self.assertIn('120',s)
                    self.assertEqual(ScriptAudit(s).executable, [])
                    self.assertNotIn('<img',s)
                self.assertIn('https://example.org/source',(root/"rehab"/"index.html").read_text())
                self.assertIn('/en/lite/' if not prefix else '/lite/',(root/"index.html").read_text())
