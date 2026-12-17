"""Offline regression tests for the public manifest."""
import copy
import csv
import io
import json
import unittest
from unittest.mock import patch
from tools import build_resource_manifest as manifest
from tools.find_sources import CATALOG, find, validate as validate_catalog


class ManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good = manifest.build()

    def row(self, kind):
        return next(i for i in self.good["records"] if i["type"] == kind)

    def test_preserves_all_upstream_sources_and_cli_search(self):
        rows=json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(validate_catalog(rows),rows)
        original = {x["id"] for x in rows}
        public = {x["id"] for x in self.good["records"] if x["type"]=="source"}
        self.assertEqual(original,public)
        self.assertIn("nhc-stroke120",{r["id"] for r in find(rows,"stroke 120","awareness")})

    def test_catalog_envelopes_are_projected_not_exported(self):
        rows = json.loads(CATALOG.read_text(encoding="utf-8"))
        catalog_record = next(row for row in rows if row.get("directory") and row.get("published"))
        item = next(row for row in self.good["records"] if row["id"] == catalog_record["id"])
        self.assertNotIn("directory", item)
        self.assertNotIn("published", item)
        self.assertEqual(item["publication_date"], catalog_record.get("publication_date", catalog_record["published"]))

    def test_all_structured_inputs_and_types_are_represented(self):
        from collections import Counter
        counts=Counter(r["type"] for r in self.good["records"])
        self.assertEqual(set(counts),manifest.KINDS)
        for kind,path in (("institution","directory/hospitals/records.json"),
                          ("device","hardware/elder-care/products.json"),
                          ("project","research/open-tools/records.json"),
                          ("idea","ideas/board.json")):
            upstream=manifest.read_json(manifest.ROOT,path)
            self.assertEqual(counts[kind],len(upstream["items"] if kind=="idea" else upstream))
        self.assertIn("guides/first-week-home.md",self.good["excluded_guides"])
        self.assertFalse(any(r.get("path") in self.good["excluded_guides"] for r in self.good["records"]))

    def test_reconstructible_and_licensed_exports(self):
        self.assertEqual(manifest.json_export(self.good),manifest.json_export(manifest.build()))
        rows=list(csv.DictReader(io.StringIO(manifest.csv_export(self.good))))
        self.assertEqual(len(rows),len(self.good["records"]))
        self.assertTrue(all(r["reuse"]=="link-only" for r in rows))
        self.assertTrue(all(r["title_zh"] and r["title_en"] for r in rows))
        self.assertEqual(manifest.markdown_export(self.good).count("### ["),len(rows))

    def test_rejects_bad_dates_draft_state_unresolved_ids_paths_and_unsafe_fields(self):
        for field,value in (("verified_on","2026-02-31"),("verified_on","20261217"),("state","draft"),
                            ("related_ids",["missing-reference"]),("source_ids",[self.row("guide")["id"]]),
                            ("path","../private.md"),("title_zh",""),("patient_notes","no"),
                            ("url","https://example.org/x?token=bad"),("url","https://127.0.0.1/x")):
            with self.subTest(field=field,value=value):
                fixture=copy.deepcopy(self.good)
                fixture["records"][0][field]=value
                with self.assertRaises(ValueError):
                    manifest.validate(manifest.ROOT,fixture)

    def test_duplicate_ids_and_normalized_source_urls(self):
        duplicate=copy.deepcopy(self.good)
        duplicate["records"].append(duplicate["records"][0])
        with self.assertRaises(ValueError):
            manifest.validate(manifest.ROOT,duplicate)
        duplicate=copy.deepcopy(self.good)
        sources=[x for x in duplicate["records"] if x["type"]=="source"]
        sources[0]["url"]="https://example.org/directory/"
        sources[1]["url"]="https://EXAMPLE.org/directory"
        with self.assertRaises(ValueError):
            manifest.validate(manifest.ROOT,duplicate)

    def test_redirect_only_from_old_id_to_live_id(self):
        fixture=copy.deepcopy(self.good)
        fixture["redirects"]["retired-stroke-url"]=self.row("guide")["id"]
        manifest.validate(manifest.ROOT,fixture)
        fixture["redirects"]["retired-stroke-url"]="missing-new-record"
        with self.assertRaises(ValueError):
            manifest.validate(manifest.ROOT,fixture)

    def test_draft_ideas_fail_closed(self):
        read=manifest.read_json
        def modified(root,path):
            source=read(root,path)
            if path=="ideas/board.json":
                source["items"][0]["status"]="draft"
            return source
        with patch.object(manifest,"read_json",side_effect=modified):
            with self.assertRaisesRegex(ValueError,"explicitly proposed"):
                manifest.build()

    def test_csv_formula_display_is_escaped_but_json_unchanged(self):
        row=dict(self.row("guide"), title_en="=1+1")
        m={"records":[row]}
        out=list(csv.DictReader(io.StringIO(manifest.csv_export(m))))
        self.assertEqual(out[0]["title_en"],"'=1+1")
        self.assertEqual(json.loads(manifest.json_export(m))["records"][0]["title_en"],"=1+1")
