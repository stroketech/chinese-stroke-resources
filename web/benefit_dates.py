"""China-local notice boundaries for static and live labels."""
from html import escape
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

CHINA = ZoneInfo("Asia/Shanghai")
# Last China calendar day, inclusive. Passing a date says nothing about
# office hours, late payment, individual eligibility or successor programs.
END = {
    "panjin-eldercare-expiry-2026": ("2026-12-31", "voucher"),
    "shenzhen-eldercare-vouchers-2026-rule": ("2026-12-31", "voucher"),
    "shenzhen-eldercare-vouchers-2026-application": ("2026-12-31", "voucher"),
    "jilin-premium-collection-2027": ("2026-12-31", "collection"),
    "chifeng-zhukang-2027": ("2026-12-31", "application"),
    "bj-medical-award-lower-limb-research": ("2026-12-31", "application"),
    "sichuan-tianfu-device-vouchers": ("2027-03-31", "period"),
    "js-lianshui-ltc": ("2028-12-31", "period"),
    "sh-ltc-assessment-2026": ("2028-05-14", "period"),
    "sh-rental-policy-2026": ("2030-12-31", "period"),
}
LABELS = {
    "voucher": ("原项目消费券已失效，续期未核实", "Original vouchers expired. Renewal unverified."),
    "collection": ("集中缴费期已过，待遇另核", "Centralized collection ended. Verify coverage separately."),
    "application": ("原申报截止日已过", "Published application deadline passed."),
    "period": ("原文件期限已过，后续政策待核", "Published period ended. Check for successor rules."),
    "historical": ("历史资料，当前受理未核实", "Historical record. Current intake unverified."),
    "unknown": ("当前受理未核实", "Current intake unverified."),
}


def notice(source_id, lang, now=None):
    instant = datetime.now(CHINA) if now is None else now
    if instant.utcoffset() is None:
        raise ValueError("Use a timezone-aware instant")
    day = instant.astimezone(CHINA).date()
    i = int(lang == "en")
    if source_id in END:
        last, kind = END[source_id]
        if day > date.fromisoformat(last):
            return LABELS[kind][i]
    return LABELS["unknown"][i]


def route_notice(route, lang, now=None):
    if route.get("status") == "dated" or route["id"] == "gx-assistive-device-fitting":
        return LABELS["historical"][int(lang == "en")]
    # Only the primary notice controls a route, never an ancillary reference.
    return live_notice(route["sources"][0], lang, now)


SCRIPT = '<script defer src="/assets/benefit-clock.js"></script>'


def live_notice(source_id, lang, now=None):
    """Keep the offline fallback. Send only the next irreversible transition."""
    fallback = notice(source_id, lang, now)
    if source_id not in END:
        return fallback
    last, kind = END[source_id]
    cutoff = datetime.fromisoformat(last).replace(tzinfo=CHINA) + timedelta(days=1)
    label = LABELS[kind][int(lang == "en")]
    return (f'<span data-cutoff="{int(cutoff.timestamp()) * 1000}" '
            f'data-ended="{escape(label, quote=True)}">{escape(fallback)}</span>')
