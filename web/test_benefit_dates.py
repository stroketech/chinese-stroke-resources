import re
import json
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import benefit_dates as dates
import benefits_page

ROOT = Path(__file__).resolve().parents[1]
MIDNIGHT = datetime(2026, 12, 31, 16, tzinfo=timezone.utc)
BEFORE = MIDNIGHT - timedelta(microseconds=1)
PANJIN = "panjin-eldercare-expiry-2026"
JILIN = "jilin-premium-collection-2027"


class BenefitDates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = {r["id"]: r for r in json.loads((ROOT / "catalog/sources.json").read_text())}
        cls.data = json.loads((ROOT / "guides/benefits/caregiver-survivor-routes.json").read_text())

    def test_same_instant_in_different_zones(self):
        for offset in (-8, 0, 8, 9):
            tz = timezone(timedelta(hours=offset))
            self.assertEqual(dates.notice(PANJIN, "en", BEFORE.astimezone(tz)),
                             "Current intake unverified.")
            self.assertIn("expired", dates.notice(PANJIN, "en", MIDNIGHT.astimezone(tz)))
        with self.assertRaises(ValueError):
            dates.notice(PANJIN, "zh", datetime(2027, 1, 1))

    def test_rendered_limits_and_expiry(self):
        for lang, stamp, expired, collected, historical in [
            ("en", "2027-01-01 00:00 China time", "Original vouchers expired",
             "Centralized collection ended. Verify coverage separately.", "Historical record"),
            ("zh", "北京时间2027-01-01 00:00", "原项目消费券已失效",
             "集中缴费期已过，待遇另核", "历史资料"),
        ]:
            for instant in (BEFORE, MIDNIGHT, datetime(2031, 1, 1, tzinfo=timezone.utc)):
                html = benefits_page.render(lang, self.data, self.catalog, instant)
                def card(key):
                    body = html.split(f'<article class="bn-card" id="{key}">')[1].split("</article>")[0]
                    return re.sub(r"<[^>]+>", "", body)
                self.assertIn(stamp, card(PANJIN))
                self.assertIn("2026-12-31", card(JILIN))
                self.assertNotIn(expired, card(JILIN))
                self.assertEqual(collected in card(JILIN), instant >= MIDNIGHT)
                for key in (PANJIN, "sz-eldercare-credit"):
                    self.assertEqual(expired in card(key), instant >= MIDNIGHT)
                    self.assertIn("未核" if lang == "zh" else "unverified", card(key))
                for key in ("tianjin-family-payment", "jingjiang-family-payment", "wuhan-respite"):
                    self.assertIn(historical, card(key))
                self.assertNotIn("Apply through Minzhengtong", html)
                self.assertNotIn("通过民政通申请", html)

    def test_no_blanket_year_end_or_default_availability(self):
        self.assertTrue(dates.END.keys() <= self.catalog.keys())
        self.assertIn("deadline passed", dates.notice("chifeng-zhukang-2027", "en", MIDNIGHT))
        for key in ("unknown", "zhaotong-lianxin-rehab-aid", "sichuan-tianfu-device-vouchers",
                    "js-lianshui-ltc", "sh-ltc-assessment-2026", "sh-rental-policy-2026"):
            self.assertEqual(dates.notice(key, "en", MIDNIGHT), "Current intake unverified.")
        april = datetime(2027, 3, 31, 16, tzinfo=timezone.utc)
        self.assertIn("period ended", dates.notice("sichuan-tianfu-device-vouchers", "en", april))

    def test_collection_cannot_use_a_voucher_notice(self):
        data = json.loads(json.dumps(self.data))
        route = next(r for r in data["routes"] if r["id"] == JILIN)
        route["sources"] = [PANJIN]
        with self.assertRaisesRegex(ValueError, "primary deadline"):
            benefits_page.validate(data, self.catalog)
