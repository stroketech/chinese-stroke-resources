import unittest
from build import city_evidence, city_section

class CityEvidence(unittest.TestCase):
    def test_understood_provinces_only(self):
        records = city_evidence("## 广东 / Guangdong\n### 深圳 / Shenzhen\n## Audit notes\n### 不应列出 / Omit me")
        self.assertEqual(records, {"guangdong": [("深圳", "Shenzhen")]})

    def test_static_bilingual_link_and_empty_state(self):
        names = [("深圳", "Shenzhen")]
        for lang in ("zh", "en"):
            page = city_section(lang, names)
            self.assertIn('lang="zh-CN">深圳', page)
            self.assertIn('lang="en">Shenzhen', page)
            self.assertIn("/directory/city-evidence.md", page)
        self.assertEqual(city_section("en", []), "")
