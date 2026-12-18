"""Public Stroke Technology links and crawl-neutral page metadata."""
import json
from html import escape

HOME = "https://www.stroke.technology/"
BRAND_STYLE = '<link rel="stylesheet" href="/assets/site-brand.css">'
SOCIALS = (
    ("instagram","Instagram · HealStroke","https://www.instagram.com/healstroke/"),
    ("linkedin","LinkedIn","https://www.linkedin.com/company/stroketech/"),
    ("youtube","YouTube","https://www.youtube.com/@stroketechnology"),
    ("tiktok","TikTok","https://www.tiktok.com/@stroke.technology"),
    ("x","X","https://x.com/stroke_tech"),
    ("facebook","Facebook","https://facebook.com/stroketechnology"),
    ("reddit","Reddit","https://www.reddit.com/r/stroketech/"),
    ("github","GitHub","https://github.com/stroketech"),
)
# Public parent landing inventory. Maturity labels follow its public listing,
# not availability, language support, clinical suitability or coverage in China.
PRODUCTS = (
    ("HealStroke","https://healstroke.com","出院后日常计划和记录","Daily recovery planning and tracking",""),
    ("HandTherapy.app","https://handtherapy.app","手部活动与练习资料","Hand activity and exercise resources",""),
    ("stroke.food","https://stroke.food","食物与照护资料","Food and care resources",""),
    ("stroke.shopping","https://stroke.shopping","辅助生活用品目录","Adaptive living equipment directory",""),
    ("StrokeHistory","https://www.strokehistory.com","卒中科学与康复史","Stroke science and care history","beta"),
    ("HomeStroke","https://homestroke.com","居家适老与无障碍","Home accessibility and safety","alpha"),
    ("AphaSay","https://aphasay.com","言语与沟通工具","Speech and communication tools","alpha"),
    ("StrokeSiren","https://strokesiren.com","预警工具项目；并非急救渠道","Alert-tool project; not an emergency contact","soon"),
    ("StrokeBill","https://www.strokebill.com","医疗账单与费用支持工具","Medical billing and cost support tools","soon"),
)
STAGES = {"beta":("测试版","Beta"),"alpha":("早期版本","Early alpha"),"soon":("筹备中","Coming soon")}
ICONS = {
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M7 10v7m0-10h.01M11 17v-7m0 2c2-4 6-2 6 1v4"/>',
    "youtube": '<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>',
    "tiktok": '<path d="M14 3v13a4 4 0 1 1-4-4m4-9c1 3 3 5 6 5v3c-2.7 0-4.4-.8-6-2"/>',
    "x": '<path d="M4 4h4l12 16h-4L4 4zm16 0L4 20"/>',
    "facebook": '<path d="M14 21v-8h3l.5-3H14V8c0-1 .5-2 2-2h2V3h-3c-3 0-4 2-4 5v2H8v3h3v8"/>',
    "reddit": '<ellipse cx="12" cy="14" rx="8" ry="5"/><path d="m12 9 1-5 5 1m-9 9h.01m6 0h.01m-6 2q3 2 6 0"/><circle cx="20" cy="5" r="2"/>',
    "github": '<path d="M8 19c-5 1-5-3-7-3m15 5v-4c0-1 .1-2-.5-2.5C19 14 21 13 21 9a5 5 0 0 0-1.5-3.5c.2-.5.7-2-0.2-3.5 0 0-1.5-.2-4 1.5a14 14 0 0 0-6.6 0C6 2 4.5 2 4.5 2c-.9 1.6-.4 3-.2 3.5A5 5 0 0 0 3 9c0 4 2 5 5.5 5.5-.5.5-.5 1.5-.5 2.5v4"/>',
}

def socials_and_products(lang, lite=False):
    i = int(lang == "en")
    t = lambda zh, en: en if i else zh
    def icon(key):
        return "" if lite else f'<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>'
    channels = "".join(f'<li><a href="{escape(url,quote=True)}">{icon(key)}<span>{escape(label)}</span></a></li>' for key,label,url in SOCIALS)
    products = []
    for name, url, zh, en, stage in PRODUCTS:
        badge = f'<small class="portfolio-stage">{STAGES[stage][i]}</small>' if stage else ""
        description = "" if lite else f'<span class="portfolio-description">{t(zh,en)}</span>'
        products.append(f'<li><a href="{escape(url,quote=True)}"><strong>{escape(name)}</strong> {badge}{description}</a></li>')
    summary = t("关注 Stroke Technology","Follow Stroke Technology")
    product_group = t("相关产品与项目","Related products and projects")
    note = t("为卒中患者及照护者打造的独立工具。产品语言、价格和地区可用性请见各站。社交平台不提供急救。",
             "Independent tools for stroke survivors and caregivers. Check each product site for language, pricing and availability. Social channels are not for emergencies.")
    wrapper = "portfolio-footer portfolio-lite" if lite else "portfolio-footer"
    return f'<div class="{wrapper}"><section aria-label="{summary}"><h2><a href="{HOME}">{summary}</a></h2><ul class="portfolio-social">{channels}</ul></section><section aria-label="{product_group}"><h2>{product_group}</h2><p>{note}</p><ul class="portfolio-products">{"".join(products)}</ul></section></div>'

def page_metadata(lang, title, description, url, collection=False):
    """Only descriptive metadata. Caller retains robots and canonical controls."""
    e = lambda s: escape(s, quote=True)
    locale = "en_US" if lang == "en" else "zh_CN"
    schema = {"@context":"https://schema.org","@type":"CollectionPage" if collection else "WebPage",
              "name":title,"description":description,"url":url,"inLanguage":"en" if lang == "en" else "zh-CN"}
    data = json.dumps(schema, ensure_ascii=False).replace("<","\\u003c")
    return (f'<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}">'
            f'<meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(url)}">'
            f'<meta property="og:locale" content="{locale}"><meta property="og:site_name" content="Chinese Stroke Resources">'
            f'<meta name="twitter:card" content="summary"><script type="application/ld+json">{data}</script>')
