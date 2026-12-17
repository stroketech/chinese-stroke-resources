"""Generate a portable, source-only bilingual resource directory. No dependencies."""
from site_brand import BRAND_STYLE, page_metadata, socials_and_products
import datetime as dt
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit, urlencode
from xml.sax.saxutils import escape as xml_escape
import contribute
import lite
import next_steps
from geography import PROVINCES, province_ids, read_ledger, export
import builders
import organizations

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "dist"
DOMAIN = "https://china.stroke.tools"
REPO = "https://github.com/stroketech/chinese-stroke-resources"
CATS = {
    "awareness": ("卒中科普", "Stroke awareness"), "prevention": ("预防与复发", "Prevention"),
    "rehab": ("康复", "Rehabilitation"), "hospital": ("医疗机构", "Care directory"),
    "benefits": ("医保与支持", "Benefits & support"), "training": ("职业与培训", "Careers & training"),
    "research": ("研究与数据", "Research & data"), "tech": ("辅具与技术", "Assistive technology"),
    "apps": ("应用与工具", "Apps & tools"), "project": ("项目与公益", "Projects & community"),
    "privacy": ("隐私与规范", "Privacy & standards"),
}
GUIDES = [
    ("急救与科普", "Emergency & awareness", "emergency/README.md"),
    ("预防与复发", "Prevention", "prevention/README.md"),
    ("康复分科", "Recovery specialties", "recovery/README.md"),
    ("出院后第一周（草稿）", "First week home (draft)", "guides/first-week-home.md"),
    ("中国卒中目录", "China care directory", "directory/README.md"),
    ("医保与支持", "Benefits & support", "guides/benefits.md"),
    ("职业与培训", "Careers & training", "careers/README.md"),
    ("研究与数据", "Research & datasets", "research/README.md"),
    ("辅具、硬件与老年科技", "Hardware & ageing technology", "hardware/README.md"),
    ("公益与社区", "Nonprofits & community", "community/README.md"),
    ("地域缺口与点子板", "Coverage gaps & ideas", "ideas/README.md"),
    ("开源工具", "Open tools", "research/open-tools/README.md"),
]
def esc(value):
    return html.escape(str(value), quote=True)

def validate(rows):
    ids, urls = set(), set()
    for row in rows:
        key, url = row["id"], row["url"]
        parsed = urlsplit(url)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in ids:
            raise ValueError("Invalid or duplicate source ID")
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or url in urls:
            raise ValueError("Invalid or duplicate public URL")
        if row["category"] not in CATS or row["reuse"] != "link-only":
            raise ValueError("Unsupported category or reuse mode")
        for col in ("title_zh", "title_en", "jurisdiction", "evidence_type", "scope_note"):
            if not isinstance(row[col], str) or not row[col].strip():
                raise ValueError(f"Missing {col}: {key}")
        dt.date.fromisoformat(row["checked"])
        ids.add(key)
        urls.add(url)
    return rows

def loc(lang, suffix=""):
    return ("/en/" if lang == "en" else "/") + suffix

def tr(lang, zh, en):
    return en if lang == "en" else zh

def source_card(row, lang):
    i = 1 if lang == "en" else 0
    title = row["title_en" if i else "title_zh"]
    alternate = row["title_zh" if i else "title_en"]
    issue = contribute.correction(row, DOMAIN + loc(lang) + "#" + row["id"])
    region_terms = " ".join(" ".join(PROVINCES[key]) for key in province_ids(row))
    return f'''<article class="source" id="{esc(row["id"])}" data-category="{esc(row["category"])}" data-query="{esc(" ".join(str(row[k]) for k in ("id","title_zh","title_en","jurisdiction","evidence_type","scope_note")) + " " + region_terms)}">
    <div class="source-top"><span class="tag">{esc(CATS[row["category"]][i])}</span><span>{esc(row["jurisdiction"])}</span></div>
    <h3>{esc(title)}</h3><p class="alt-title">{esc(alternate)}</p>
    <p class="scope">{esc(row["scope_note"])}</p>
    <dl><div><dt>{tr(lang,"证据类型","Evidence")}</dt><dd>{esc(row["evidence_type"])}</dd></div><div><dt>{tr(lang,"目录核查日期","Catalog check date")}</dt><dd><time datetime="{esc(row["checked"])}">{esc(row["checked"])}</time></dd></div></dl>
    <div class="source-actions"><a href="{esc(row["url"])}">{tr(lang,"查看原始来源","Original source")} ↗</a><a href="{esc(issue)}">{tr(lang,"建议纠正","Suggest correction")}</a><a href="#{esc(row["id"])}">{tr(lang,"链接","Permalink")}</a></div>
    </article>'''

def city_evidence(markdown):
    """Read city headings from the public ledger without treating them as services."""
    sections = {}
    province = None
    lookup = {f"{names[0]} / {names[1]}": key for key, names in PROVINCES.items()}
    for line in markdown.splitlines():
        if line.startswith("## "):
            province = lookup.get(line[3:].strip())
        elif province and line.startswith("### "):
            heading = line[4:].strip()
            names = heading.split(" / ", 1)
            if len(names) == 2 and all(names):
                sections.setdefault(province, []).append((names[0], names[1]))
    return sections


def city_section(lang, cities):
    if not cities:
        return ""
    links = "".join(f'<li><span lang="zh-CN">{esc(zh)}</span> · <span lang="en">{esc(en)}</span></li>' for zh, en in cities)
    title = tr(lang, "已核查的城市资料", "Cities in the evidence ledger")
    note = tr(lang, "城市收录不代表医疗机构认证、服务可用或覆盖完整。原始台账列有来源和待核查缺口。", "A city entry does not establish facility certification, live service availability, or complete coverage. See the original ledger for sources and gaps.")
    label = tr(lang, "查看双语城市台账", "Read the bilingual city ledger")
    return f'<section class="contribute" id="city-evidence" aria-labelledby="city-evidence-title"><h2 id="city-evidence-title">{title}</h2><p>{note}</p><ul>{links}</ul><p><a href="{REPO}/blob/main/directory/city-evidence.md">{label}</a></p></section>'


def render(rows, lang, category=None, province=None, ledger=None, cities=None):
    en = lang == "en"
    i = int(en)
    title = tr(lang,"中文卒中资源库｜中国中风康复、照护与公益资源","Chinese Stroke Resources | Stroke Recovery, Care & Community in China")
    desc = tr(lang,"查找中国大陆的卒中科普、康复、医疗机构、职业培训、公益与研究技术资源。查看原始来源，参与双语资源共建。","Find bilingual, source-linked stroke education, rehabilitation, care directories, professional training and research in mainland China. Browse resources and contribute on GitHub.")
    suffix = f"categories/{category}/" if category else ""
    all_rows = rows
    if province:
        suffix = f"provinces/{province}/"
        rows = [row for row in rows if province in province_ids(row)]
        name = PROVINCES[province][i]
        title = tr(lang,f"{name}卒中资源｜中文卒中资源库",f"{name} Stroke Resources | Chinese Stroke Resources")
        desc = tr(lang,f"浏览{name}现有目录来源和待核查资源。收录并不代表覆盖完整或可以转诊。",f"Browse documented sources for {name} and contribute missing references. This is not complete coverage or a referral service.")
    if category:
        rows = [row for row in rows if row["category"] == category]
        title = f"{CATS[category][i]} | " + tr(lang,"中文卒中资源库","Chinese Stroke Resources")
        desc = tr(lang,f"浏览{CATS[category][i]}的目录来源、原始链接、核查日期和证据范围。",f"Browse {CATS[category][i].lower()} source listings, original links, check dates and evidence scope.")
    province_links = "".join(f'<a class="guide province" href="{loc(lang, f"provinces/{key}/")}"><span>{esc(names[i])}</span><span>{sum(key in province_ids(row) for row in all_rows)}</span></a>' for key,names in PROVINCES.items())
    current_coverage = ""
    if province and ledger:
        n = ledger[province]["batch_named_records"]
        proposal = REPO + "/issues/new?" + urlencode({"title": f"Local resource / 地方资源: {PROVINCES[province][0]}", "body": "Provide an official public URL, issuer, publication date, province/city, service category and limitations. No personal or patient information."})
        current_coverage = f'<section class="contribute"><h2>{tr(lang,"地方覆盖核查","Local coverage audit")}</h2><p>{tr(lang,"当前地区仍待完整核查。目录来源数量与台账中的本批具名记录数量不是同一指标。","Coverage remains incomplete. Catalog source counts and the ledger’s named records for this batch are different measures.")}</p><p><strong>{n}</strong> {tr(lang,"本批具名记录（不代表机构总数）","named records in this ledger batch (not a total facility count)")}</p><p><a href="{REPO}/blob/main/directory/coverage.md">{tr(lang,"查看原始覆盖台账","View original coverage ledger")}</a> · <a href="{esc(proposal)}">{tr(lang,"贡献本地来源","Contribute a local source")}</a></p></section>'
    category_links = "".join(f'<a class="guide" href="{loc(lang, f"categories/{key}/")}"><span>{esc(labels[i])}</span><span>{sum(row["category"] == key for row in all_rows)}</span></a>' for key,labels in CATS.items() if any(row["category"] == key for row in all_rows))
    categories = "".join(f'<option value="{k}">{esc(v[i])}</option>' for k,v in CATS.items() if not category or category == k)
    builder_label = tr(lang, "开发者指南", "Builder guide")
    builder_card = f'<a class="guide" href="{loc(lang, "builders/")}"><span>{builder_label}</span><span aria-hidden="true">→</span></a>'
    guide_cards = f'<a class="guide" href="{loc(lang,next_steps.PATH)}"><span>{tr(lang,"出院后下一步","After discharge: next steps")}</span><span aria-hidden="true">→</span></a>' + builder_card + "".join(f'<a class="guide" href="{REPO}/blob/main/{p}"><span>{esc((zh,eng)[i])}</span><span aria-hidden="true">↗</span></a>' for zh,eng,p in GUIDES)
    cards = "".join(source_card(r,lang) for r in rows)
    nav = tr(lang,"资源","Resources")
    return f'''<!doctype html><html lang="{"en" if en else "zh-CN"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
    <link rel="canonical" href="{DOMAIN}{loc(lang,suffix)}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}{loc("zh",suffix)}"><link rel="alternate" hreflang="en" href="{DOMAIN}{loc("en",suffix)}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{loc("zh",suffix)}">{'<meta name="robots" content="noindex,follow">' if province or (category and len(rows)<3) else ""}
    {page_metadata(lang,title,desc,DOMAIN+loc(lang,suffix),collection=True)}{BRAND_STYLE}
    <meta name="theme-color" content="#0e3134"><link rel="icon" type="image/png" href="/assets/stroke-technology-icon.png"><link rel="apple-touch-icon" href="/assets/stroke-technology-icon.png"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/search.js" defer></script></head><body>
    <a class="skip" href="#main">{tr(lang,"跳到内容","Skip to content")}</a>
    <header><div class="shell bar"><a class="brand" href="{loc(lang)}"><span class="brand-mark"><img src="/assets/stroke-technology-icon.png" alt="" width="36" height="36"></span><span class="brand-name"><span>Stroke <b>Technology</b></span><small>{tr(lang,"中文卒中资源库","Chinese Stroke Resources")}</small></span></a><nav aria-label="{tr(lang,"导航","Navigation")}"><a href="#guides">{tr(lang,"指南","Guides")}</a><a href="#resources">{nav}</a><a href="#provinces">{tr(lang,"省市","Regions")}</a><a href="{loc(lang,'contribute/')}">{tr(lang,"参与","Contribute")}</a><a lang="{"zh-CN" if en else "en"}" href="{loc("zh" if en else "en",suffix)}">{"中文" if en else "English"}</a></nav></div></header>
    <aside class="emergency" aria-label="{tr(lang,"急救提醒","Emergency notice")}"><div class="shell"><strong>{tr(lang,"疑似卒中：在中国大陆立即拨打 120。","Suspected stroke in mainland China: call 120 immediately.")}</strong> {tr(lang,"即使症状缓解，也要立即求助。","Even if symptoms improve.")} <a href="https://www.nhc.gov.cn/xcs/c100122/202409/091e0e2947bb410d95fe2d45933afa7b.shtml">{tr(lang,"官方科普","Official guidance")}</a></div></aside>
    <main id="main" class="shell">
    <section class="hero"><div><p class="eyebrow"><span class="region-dot" aria-hidden="true"></span>{tr(lang,"中国 · 公开公益资源","China · Open public-good resources")}</p><h1>{esc(PROVINCES[province][i]) + tr(lang,"卒中资源"," stroke resources") if province else esc(CATS[category][i]) if category else tr(lang,"中文卒中资源库","Chinese Stroke Resources")}</h1><p>{esc(desc)}</p><div class="hero-actions">{f'<a class="primary" href="{loc(lang,next_steps.PATH)}">{tr(lang,"出院后下一步","After discharge: next steps")}</a>' if not province and not category else ""}<a class="{"secondary" if not province and not category else "primary"}" href="#resources">{tr(lang,"浏览资源","Browse resources")}</a><a class="secondary" href="{REPO}">GitHub ↗</a><a class="secondary" href="{loc(lang,'lite/')}">{tr(lang,"省流模式","Low-data mode")}</a><a class="secondary" href="{loc(lang,'organizations/')}">{tr(lang,"机构与公益","Organizations")}</a><a class="secondary builder-link" href="{loc(lang,'builders/')}">{builder_label}</a></div></div><div class="hero-data"><strong>{len(rows)}</strong><span>{tr(lang,"目录来源","Catalog sources")}</span><small>{tr(lang,"收录不代表临床认可","Listing is not clinical endorsement")}</small></div></section>
    {current_coverage}
    {city_section(lang, (cities or {}).get(province, []))}
    <section id="provinces"><div class="section-heading"><h2>{tr(lang,"按省级地区浏览","Browse mainland regions")}</h2><p>{tr(lang,"31 个省级地区，数字为当前明确归属的目录来源数；零表示尚未收录，不表示没有服务。","31 mainland jurisdictions. Counts reflect explicitly assigned catalog sources; zero means not listed here, not absence of services.")}</p></div><details {"open" if not province and not category else ""}><summary>{tr(lang,"查看全部省级地区","Show all province-level regions")}</summary><div class="guide-grid province-grid">{province_links}</div></details></section>
    <section id="guides"><div class="section-heading"><h2>{tr(lang,"按主题浏览","Browse by topic")}</h2><p>{tr(lang,"指南在 GitHub 上阅读，保留草稿与审阅状态。","Read the original GitHub guides, including draft and review status.")}</p></div><div class="guide-grid">{guide_cards}</div></section>
    <section aria-label="{tr(lang,"资源分类","Resource categories")}"><div class="section-heading"><h2>{tr(lang,"资源分类","Resource categories")}</h2><p><a href="{loc(lang)}#resources">{tr(lang,"查看全部来源","View all sources")}</a></p></div><div class="guide-grid">{category_links}</div></section><section id="resources"><div class="section-heading"><h2>{tr(lang,"查找来源","Find sources")}</h2><p>{tr(lang,"目录仅供参考，不用于急救转诊、诊断或个体治疗。","Directory for reference only, not emergency routing, diagnosis or individual treatment.")}</p></div>
    <div class="filters" hidden><div><label for="query">{tr(lang,"搜索主题（不要输入个人信息）","Search topics (no personal details)")}</label><input id="query" type="search" autocomplete="off" maxlength="120" placeholder="{tr(lang,"例如：康复、深圳、失语","e.g. rehab, Shenzhen, aphasia")}"></div><div><label for="category">{tr(lang,"资源分类","Category")}</label><select id="category"><option value="">{tr(lang,"全部分类","All categories")}</option>{categories}</select></div><button id="reset" type="button">{tr(lang,"清除","Reset")}</button></div>
    <p id="count" role="status" aria-live="polite" data-of="{tr(lang,"条匹配来源","matching sources")}">{len(rows)} {tr(lang,"条目录来源","catalog sources")}</p>
    <p id="empty" hidden>{tr(lang,"未找到匹配来源。请选择更广泛的主题或提交缺失资源。","No matching sources. Broaden your query or propose a missing resource.")} <a href="#contribute">{tr(lang,"参与共建","Contribute")}</a> · <a href="{loc(lang,next_steps.PATH)}#no-local-results">{tr(lang,"没有本地结果怎么办","What to do without a local match")}</a></p>
    <noscript><p>{tr(lang,"无需 JavaScript 即可浏览所有来源。","All sources are available without JavaScript.")}</p></noscript>
    <div class="source-grid">{cards}</div>{f'<p>{tr(lang,"目前暂无明确归属的来源，请贡献可核实的地方公开资料。","No explicitly assigned sources yet. Help contribute verifiable public local references.")}</p>' if province and not rows else ""}<p><a href="/data/sources.json">{tr(lang,"下载来源 JSON（仅链接）","Download source JSON (link-only)")}</a></p></section>
    <section class="contribute" id="contribute"><h2>{tr(lang,"一起建设中文卒中资源库","Help build this resource library")}</h2><p>{tr(lang,"欢迎翻译、临床审阅、目录核实、无障碍与软件贡献。不要上传病历、照片、处方、联系方式或其他个人信息。","Contribute translation, clinical review, source verification, accessibility or software. Never upload patient records, photos, prescriptions, contact details or other personal information.")}</p><div class="hero-actions"><a class="primary" href="{loc(lang,'contribute/')}">{tr(lang,"开始贡献","Start contributing")}</a><a class="secondary" href="{REPO}/issues">{tr(lang,"查看开放任务","Open issues")}</a><a class="secondary" href="{REPO}/issues/new/choose">{tr(lang,"提交资源","Submit resource")}</a></div></section></main>
    <footer class="shell"><a class="footer-brand" href="https://www.stroke.technology/"><img src="/assets/stroke-technology-icon.png" alt="" width="28" height="28"><span>Stroke <b>Technology</b></span></a><p>{tr(lang,"Stroke Technology 发起的公益项目。链接保留原始权利；核查日期不代表目前服务、资格或临床认可。","A public-good project from Stroke Technology. Linked assets retain their rights; check dates do not guarantee current service, eligibility or clinical endorsement.")}</p><a href="{loc(lang,'contribute/')}">{tr(lang,"贡献指南","Contribution guide")}</a> · <a href="{REPO}">GitHub</a>{socials_and_products(lang)}</footer></body></html>'''

def build():
    rows = validate(json.loads((ROOT / "catalog/sources.json").read_text(encoding="utf-8")))
    ledger = read_ledger(ROOT / "directory/coverage.md")
    cities = city_evidence((ROOT / "directory/city-evidence.md").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    for directory in ("en", "assets", "data"):
        (OUT / directory).mkdir(exist_ok=True)
    for lang, path in (("zh", "index.html"), ("en", "en/index.html")):
        (OUT / path).write_text(render(rows,lang,ledger=ledger), encoding="utf-8")
        for category in CATS:
            if not any(row["category"] == category for row in rows):
                continue
            path = OUT / loc(lang, f"categories/{category}/").strip("/") / "index.html"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render(rows, lang, category, ledger=ledger), encoding="utf-8")
        for province in PROVINCES:
            path = OUT / loc(lang, f"provinces/{province}/").strip("/") / "index.html"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render(rows, lang, province=province, ledger=ledger, cities=cities), encoding="utf-8")
    for file in ("style.css", "search.js", "site-brand.css"):
        shutil.copyfile(ROOT / "web" / file, OUT / "assets" / file)
    shutil.copyfile(ROOT / "web" / "brand" / "stroke-technology-icon.png", OUT / "assets" / "stroke-technology-icon.png")
    (OUT / "data/sources.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT / "data/geography.json").write_text(json.dumps(export(rows,ledger),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for lang in ("zh","en"):
        page = OUT / loc(lang,"contribute/").strip("/") / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(contribute.render(lang), encoding="utf-8")
    (OUT / "data/public-resource-template.md").write_text(contribute.TEMPLATE, encoding="utf-8")
    lite.make_lite(OUT, rows, CATS)
    urls = [DOMAIN + loc(lang,suffix) for lang in ("zh","en") for suffix in ("","contribute/")]
    urls += [DOMAIN + loc(lang, f"categories/{category}/") for lang in ("zh","en") for category in CATS if sum(row["category"] == category for row in rows) >= 3]
    benefits = json.loads((ROOT / "guides/benefits/local-pathways.json").read_text(encoding="utf-8"))
    urls += next_steps.build(OUT, rows, benefits["rows"])
    shutil.copyfile(ROOT / "web/next-steps.css", OUT / "assets/next-steps.css")
    org_indexing = os.environ.get("VERCEL_ENV") == "production" and os.environ.get("CHINA_STROKE_ALLOW_INDEXING") == "1"
    urls += organizations.build(OUT, rows, indexable=org_indexing)
    for file in ("organizations.css", "organizations.js"):
        shutil.copyfile(ROOT / "web" / file, OUT / "assets" / file)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+ "".join(f"<url><loc>{xml_escape(u)}</loc></url>" for u in urls) +"</urlset>\n",encoding="utf-8")
    # Preview is not an instruction to deploy or change live crawler policy.
    production_indexing = os.environ.get("VERCEL_ENV") == "production" and os.environ.get("CHINA_STROKE_ALLOW_INDEXING") == "1"
    robots = (f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n" if production_indexing
              else "User-agent: *\nDisallow: /\n# Indexing is an explicit production setting.\n")
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    shutil.copyfile(ROOT / "web" / "builders.css", OUT / "assets" / "builders.css")
    builders.build(OUT, ROOT / "builders/checklist.json")
    print(f"Generated {len(rows)} source cards in each locale at {OUT}")

if __name__ == "__main__":
    build()
