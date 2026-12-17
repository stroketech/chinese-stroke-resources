import tempfile, unittest
from pathlib import Path
import burden

class BurdenTests(unittest.TestCase):
    def test_measures_and_intervals(self):
        d=burden.read_data()
        self.assertEqual([r["unit"] for r in d["national"]],["people","cases","deaths","years"])
        self.assertEqual(d["surveillance"]["year"],2021)
        self.assertEqual(d["rehabilitation"]["year"],2019)
        yld=next(r for r in d["trends"] if r["id"]=="yld")
        self.assertLess(yld["ui"][0],0)
        self.assertGreater(yld["ui"][1],0)

    def test_both_routes_data_asset_and_no_client_scripts(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            (out/"data").mkdir()
            burden.build(out)
            self.assertEqual((out/"data/china-stroke-burden.json").read_bytes(),burden.DATA.read_bytes())
            for loc in ("","en"):
                text=(out/loc/"data/index.html").read_text()
                self.assertEqual(text.count("class=\"data-trend\""),7)
                self.assertEqual(text.count("class=\"data-demographic\""),3)
                self.assertNotIn("<script",text)
                self.assertIn("175.58",text)
                self.assertIn("120",text)
