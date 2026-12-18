"""Regression checks for the December 2025 Nanyang emergency-map evidence."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROSTER_URL = "https://zyy.nanyang.gov.cn/2025/12-16/1361075.html"


class HenanRosterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = json.loads((ROOT / "directory/hospitals/records.json").read_text())
        cls.nanyang = [r for r in records if r["source_url"] == ROSTER_URL]

    def test_participants_and_coordinator_are_distinct(self):
        self.assertEqual(len({r["id"] for r in self.nanyang}), 22)
        self.assertEqual(len({r["name_zh"] for r in self.nanyang}), 22)
        participants = [r for r in self.nanyang if r["evidence_class"] == "ems-network-historical"]
        coordinators = [r for r in self.nanyang if r["evidence_class"] == "ems-network-coordinator-historical"]
        self.assertEqual(len(participants), 21)
        self.assertEqual([r["id"] for r in coordinators], ["nanyang-central"])
        self.assertEqual({r["source_year"] for r in self.nanyang}, {2025})

    def test_dated_network_records_do_not_claim_live_capacity(self):
        self.assertTrue(all(r["current_capacity"] is None for r in self.nanyang))
        self.assertEqual({r["locality"] for r in self.nanyang if r["id"].startswith("dengzhou-")}, {"邓州"})

    def test_markdown_has_each_roster_row_once(self):
        text = (ROOT / "directory/hospitals/README.md").read_text()
        for row in self.nanyang:
            self.assertEqual(text.count(f"| {row['name_zh']} / "), 1)
