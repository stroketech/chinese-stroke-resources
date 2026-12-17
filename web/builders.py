"""Render a no-script, bilingual builders guide from reviewed source data."""
from site_brand import BRAND_STYLE, page_metadata, socials_and_products
import json
import re
from html import escape
from urllib.parse import urlsplit

DOMAIN = "https://china.stroke.tools"
REPO = "https://github.com/stroketech/chinese-stroke-resources"
ID = re.compile(r"[a-z][a-z0-9-]{0,63}")


def validate(payload):
    def pair(value):
        return isinstance(value, dict) and all(
            isinstance(value.get(lang), str) and value[lang].strip()
            for lang in ("zh", "en")
        )

    sections = payload.get("sections") if isinstance(payload, dict) else None
    if not isinstance(sections, list) or not sections:
        raise ValueError("Builder guide needs sections")
    seen = set()
    for row in sections:
        key = row.get("id") if isinstance(row, dict) else None
        if not isinstance(key, str) or not ID.fullmatch(key) or key in seen:
            raise ValueError("Invalid or duplicate builder section identifier")
        seen.add(key)
        if not pair(row.get("title")) or not pair(row.get("summary")):
            raise ValueError(f"Incomplete bilingual title or summary: {key}")
        checks = row.get("checks")
        sources = row.get("sources")
        if not isinstance(checks, list) or not checks or not all(pair(v) for v in checks):
            raise ValueError(f"Missing bilingual checklist: {key}")
        if not isinstance(sources, list) or not sources:
            raise ValueError(f"Missing references: {key}")
        for src in sources:
            url = src.get("url") if isinstance(src, dict) else None
            if not isinstance(url, str) or not url or any(c.isspace() or c == chr(92) or ord(c) < 32 for c in url):
                raise ValueError(f"Invalid reference: {key}")
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or not pair(src.get("label")):
                raise ValueError(f"Reference must be public HTTPS with both labels: {key}")
    return sections


def render(sections, lang):
    en = lang == "en"
    root, peer = ("/en/", "/") if en else ("/", "/en/")
    choose = lambda zh, eng: eng if en else zh
    tag = choose("zh-CN", "en")
    title = choose("卒中工具开发者指南", "Build for stroke care in China")
    desc = choose(
        "面向开发者的双语指南：在中国开发卒中工具时，如何考虑合规、医疗人工智能、开源硬件和无障碍。",
        "A source-linked guide to compliance, healthcare AI, open hardware and disability access when building stroke tools for mainland China.",
    )
    route = root + "builders/"
    route_other = peer + "builders/"
    nav = []
    cards = []
    for row in sections:
        key = row["id"]
        label = escape(row["title"][lang])
        nav.append(f'<li><a href="#topic-{key}">{label}</a></li>')
        checks = "".join(f'<li>{escape(text[lang])}</li>' for text in row["checks"])
        refs = "".join(
            f'<li><a href="{escape(src["url"], quote=True)}">{escape(src["label"][lang])}</a></li>'
            for src in row["sources"]
        )
        cards.append(f"""
        <section class="builder-card" id="topic-{key}" aria-labelledby="heading-{key}">
            <h2 id="heading-{key}">{label}</h2>
            <p>{escape(row["summary"][lang])}</p>
            <ul class="builder-checks">{checks}</ul>
            <h3>{choose("原始来源", "Sources")}</h3>
            <ul class="builder-refs">{refs}</ul>
        </section>""")
    return f"""<!doctype html><html lang="{tag}"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)} | {choose("中文卒中资源库", "Chinese Stroke Resources")}</title>
    <meta name="description" content="{escape(desc, quote=True)}">
    <meta name="robots" content="noindex,follow">
    {page_metadata(lang,title,desc,DOMAIN+route)}{BRAND_STYLE}
    <link rel="canonical" href="{DOMAIN}{route}">
    <link rel="alternate" hreflang="zh-CN" href="{DOMAIN}/builders/">
    <link rel="alternate" hreflang="en" href="{DOMAIN}/en/builders/">
    <link rel="alternate" hreflang="x-default" href="{DOMAIN}/builders/">
    <meta name="theme-color" content="#0e3134">
    <link rel="icon" type="image/png" href="/assets/stroke-technology-icon.png">
    <link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/builders.css"></head><body>
    <a class="skip" href="#main">{choose("跳到内容", "Skip to content")}</a>
    <header><div class="shell bar">
       <a class="brand" href="{root}"><span class="brand-mark"><img src="/assets/stroke-technology-icon.png" alt="" width="36" height="36"></span>
       <span class="brand-name"><span>Stroke <b>Technology</b></span><small>{choose("中文卒中资源库", "Chinese Stroke Resources")}</small></span></a>
       <nav aria-label="{choose("导航", "Navigation")}"><a href="{root}">{choose("返回资源库", "Resource library")}</a>
       <a href="{root}contribute/">{choose("参与共建", "Contribute")}</a>
       <a href="{route_other}" lang="{choose("en", "zh-CN")}">{choose("English", "中文")}</a></nav>
    </div></header>
    <aside class="emergency" aria-label="{choose("急救提醒", "Emergency notice")}"><div class="shell">
    <strong>{choose("疑似卒中：在中国大陆立即拨打 120。", "Suspected stroke in mainland China: call 120 immediately.")}</strong>
    {choose("即使症状缓解，也要立即求助。", "Even if symptoms improve.")}</div></aside>
    <main id="main" class="shell builder-page">
        <section class="hero builder-hero"><div><p class="eyebrow"><span class="region-dot" aria-hidden="true"></span>
        {choose("开发者入口 · 公益项目", "Builder hub · Public-good project")}</p><h1>{escape(title)}</h1><p>{escape(desc)}</p>
        <div class="hero-actions"><a class="primary" href="#topics">{choose("查看主题", "Browse topics")}</a>
        <a class="secondary" href="{REPO}/blob/main/builders/README.md">{choose("GitHub 完整指南", "Full GitHub guide")}</a></div></div></section>
        <p class="builder-note"><strong>{choose("规划参考，不是审批结论。", "Planning guide, not a determination.")}</strong>
        {choose("不提供法律或个体医疗建议。向中国本地专业人员核实产品用途、适用法规和临床安全要求；请勿在 GitHub 上传患者或个人信息。",
        "Not legal or personal medical advice. Confirm intended use, applicable rules and clinical safety with qualified local professionals. Never post patient or personal information on GitHub.")}</p>
        <nav class="builder-index" id="topics" aria-labelledby="topics-label">
        <h2 id="topics-label">{choose("按主题浏览", "Topics at a glance")}</h2>
        <ul>{"".join(nav)}</ul></nav>
        <div class="builder-topics">{"".join(cards)}</div>
    </main>
    <footer class="shell"><p>{choose("Stroke Technology 发起的公益项目。", "A public-good project from Stroke Technology.")}</p>
    <a href="{REPO}">GitHub</a> · <a href="{root}contribute/">{choose("贡献指南", "Contribution guide")}</a>{socials_and_products(lang)}</footer>
    </body></html>"""


def build(out, source):
    sections = validate(json.loads(source.read_text(encoding="utf-8")))
    for lang, route in (("zh", "builders"), ("en", "en/builders")):
        folder = out / route
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render(sections, lang), encoding="utf-8")
