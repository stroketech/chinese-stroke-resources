"""Verify scope boundaries in the Guangxi addendum; no network required."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GuangxiEvidenceTests(unittest.TestCase):
    def test_named_records_match_catalog_without_capacity_or_roster_inference(self):
        sources = json.loads((ROOT / "catalog/sources.json").read_text())
        rows = json.loads((ROOT / "directory/hospitals/records.json").read_text())
        names = {
            "钦州市第一人民医院",
            "河池市人民医院",
            "河池市第三人民医院",
            "来宾市人民医院",
        }
        selected = [r for r in rows if r["name_zh"] in names]
        self.assertEqual(len(selected), len(names))
        self.assertEqual({r["name_zh"] for r in selected}, names)
        urls = {s["url"] for s in sources if s["id"].startswith("gx-")}
        for row in selected:
            self.assertIn(row["source_url"], urls)
            self.assertIsNone(row["current_capacity"])
        classes = {r["name_zh"]: r["evidence_class"] for r in selected}
        self.assertEqual(classes["来宾市人民医院"], "research-center-network-project-dated-not-designation")
        self.assertNotIn("防城港", {r["locality"] for r in selected})

    def test_audited_city_and_named_facility_have_different_counts(self):
        doc = (ROOT / "directory/city-evidence.md").read_text()
        for heading in ("钦州 / Qinzhou", "防城港 / Fangchenggang", "河池 / Hechi", "来宾 / Laibin"):
            self.assertIn("#### " + heading, doc)
        self.assertIn("No original local study or denominator-defined citywide measure verified", doc)
