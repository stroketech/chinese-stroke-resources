"""HTML-first homepage navigation; runs without browser dependencies."""
import re
import unittest
from pathlib import Path
from build import render, ROOT, CATS, validate
from geography import read_ledger
import json


class HomeNavigation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = validate(json.loads((ROOT / "catalog/sources.json").read_text(encoding="utf-8")))
        cls.ledger = read_ledger(ROOT / "directory/coverage.md")

    def test_tasks_and_emergency_in_both_languages(self):
        for lang, prefix in (("zh", "/"), ("en", "/en/")):
            with self.subTest(locale=lang):
                doc = render(self.rows, lang, ledger=self.ledger)
                self.assertEqual(re.findall(r'class="task-card" href="([^"]+)"', doc),
                                 ["#guides", "#provinces", prefix + "organizations/", "#resources"])
                self.assertLess(doc.index('href="tel:120"'), doc.index('class="task-panel"'))
                self.assertLess(doc.index('class="task-panel"'), doc.index('class="province-picker"'))
                for anchor in ("guides", "provinces", "resources"):
                    self.assertEqual(doc.count(f'id="{anchor}"'), 1)
                self.assertIn(f'href="{prefix}lite/"', doc)
                self.assertEqual(len(re.findall(r'class="guide province"', doc)), 31)
                for name in ("province-picker", "category-picker", "guide-picker"):
                    self.assertIn(f'<details class="{name}"><summary>', doc)

    def test_subpages_preserve_results_and_scope(self):
        for doc in (render(self.rows, "en", province="guangdong", ledger=self.ledger),
                    render(self.rows, "zh", category=next(iter(CATS)), ledger=self.ledger)):
            self.assertNotIn('class="task-panel"', doc)
            self.assertIn('id="query"', doc)
            self.assertIn('href="tel:120"', doc)
            self.assertIn('class="source-grid"', doc)


if __name__ == "__main__":
    unittest.main()
