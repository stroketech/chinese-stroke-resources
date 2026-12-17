import json
import unittest
from pathlib import Path
from build import city_evidence
from geography import province_ids

ROOT = Path(__file__).resolve().parents[1]

class EastGuangdong(unittest.TestCase):
    def test_cities_resolve_to_guangdong_and_have_evidence(self):
        names = {"Shantou", "Shanwei", "Jieyang", "Chaozhou"}
        audit = (ROOT / "directory/city-evidence.md").read_text()
        self.assertTrue(names <= {en for _, en in city_evidence(audit)["guangdong"]})
        sources = json.loads((ROOT / "catalog/sources.json").read_text())
        for name in names:
            local = [row for row in sources if row["jurisdiction"].endswith(" / " + name)]
            self.assertTrue(local, name)
            self.assertTrue(all(province_ids(row) == ("guangdong",) for row in local))

    def test_aid_rules_not_confused_with_long_term_care_consultations(self):
        catalog = {row["id"]: row for row in json.loads((ROOT / "catalog/sources.json").read_text())}
        pathways = json.loads((ROOT / "guides/benefits/local-pathways.json").read_text())["rows"]
        for prefix in ("shantou", "shanwei", "chaozhou"):
            row = next(r for r in pathways if r["id"] == prefix + "-means-tested-aid")
            self.assertEqual(row["type"], "means-tested-aid")
            self.assertTrue(all(catalog[s]["category"] == "benefits" and "-ltc-" not in s for s in row["sources"]))
