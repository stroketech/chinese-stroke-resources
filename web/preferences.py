"""Local resource ordering controls. No inference or server submission."""
from html import escape
from geography import PROVINCES

ASSET = '<script src="/assets/preferences.js" defer></script>'
ROLES = (
    ("survivor", "卒中康复者", "Stroke survivor"),
    ("caregiver", "家属或照护者", "Family member or caregiver"),
    ("clinician", "医护或康复专业人员", "Health or rehabilitation professional"),
    ("researcher", "研究人员或学生", "Researcher or student"),
    ("builder", "开发者或公益组织", "Builder or nonprofit"),
)

def controls(lang, province=None):
    t = lambda zh, en: en if lang == "en" else zh
    esc = lambda s: escape(s, quote=True)
    options = "".join(f'<option value="{key}">{t(zh,en)}</option>' for key, zh, en in ROLES)
    provinces = "".join(f'<option value="{key}">{esc(labels[lang == "en"])}</option>' for key, labels in PROVINCES.items())
    suggestion = ""
    if province:
        region = PROVINCES[province][lang == "en"]
        suggestion = f'<button type="button" id="pref-suggest" value="{province}">{t("选择当前页面地区：", "Use the region on this page: ")}{esc(region)}</button>'
    return f'''<details id="resource-preferences" class="resource-preferences" hidden
      data-saved="{t("已应用偏好", "Preferences applied")}" data-cleared="{t("已清除偏好", "Preferences cleared")}"
      data-device="{t("已保存在此浏览器", "Saved in this browser")}"
      data-tab="{t("仅在当前标签页使用", "Applies in this tab only")}"
      data-partial-tab="{t("未能清除此标签页之前的临时偏好；重新加载后可能恢复旧设置。", "An earlier tab-only choice could not be removed and may return on reload.")}"
      data-partial-device="{t("无法更新浏览器保存的偏好；之前保存的选择可能仍然存在。", "Browser-saved choices could not be updated; older saved choices may remain.")}"
      data-partial-clear="{t("已清除本页偏好，但浏览器未能清除所有保存的选择。", "Cleared on this page, but the browser could not remove all saved choices.")}"
      data-memory="{t("浏览器未允许保存，仅在本页使用", "Storage unavailable; applies on this page only")}">
    <summary>{t("浏览偏好", "Browse preferences")} <span id="pref-active" hidden>{t("已启用", "On")}</span></summary>
    <form class="pref-panel" aria-describedby="pref-privacy">
      <p id="pref-privacy">{t("选择您想优先查看的内容。选项仅保留在此浏览器，不会发送给我们。我们不读取 IP 或请求设备定位。共用设备请勿勾选记住。", "Choose what to see first. These choices stay in this browser and are not sent to us. We do not look up your IP for this feature or request device location. On a shared device, leave Remember unchecked.")}</p>
      <label for="pref-role">{t("我在为谁查找资源？", "I’m browsing as")}</label>
      <select id="pref-role"><option value="">{t("不选择", "No preference")}</option>{options}</select>
      <label for="pref-province">{t("优先查看哪个省级地区？", "Which mainland region should come first?")}</label>
      <select id="pref-province"><option value="">{t("不选择", "No preference")}</option>{provinces}</select>
      {suggestion}
      <label class="pref-remember"><input id="pref-remember" type="checkbox"> {t("在此浏览器记住我的选择", "Remember my choices in this browser")}</label>
      <div class="pref-actions"><button class="primary" type="submit">{t("应用偏好", "Apply preferences")}</button><button class="secondary" type="button" id="pref-clear">{t("清除偏好", "Clear preferences")}</button></div>
    </form></details>'''

def status(lang):
    return ('<p id="preference-status" class="preference-status" role="status" aria-live="polite" '
            'aria-atomic="true" data-ranked="' + (
                'Preferred region and topics are shown first. This does not change your filters or indicate service availability.'
                if lang == "en" else '优先显示所选地区和主题。不会改变筛选条件，也不表示服务当前可用。')
            + '"></p>')
