"""Static bilingual directory of observed stroke-related sources."""
from site_brand import BRAND_STYLE, socials_and_products
import csv
import json
import re
from html import escape as e
from urllib.parse import urlsplit
from geography import PROVINCES

DOMAIN = "https://china.stroke.tools"
KINDS = {
    "association": ("学会或协会", "Association"), "foundation": ("基金会", "Foundation"),
    "government": ("政府机构", "Government"), "hospital": ("医院", "Hospital"),
    "research": ("研究机构", "Research"), "community": ("社区组织", "Community"),
    "network": ("网络或协作项目", "Network"),
}
TYPES = {"organization": ("机构", "Organization"), "program": ("项目", "Program"), "service": ("服务", "Service")}
STATUSES = {"public-information": ("公开信息", "Public information"), "historical": ("历史记录", "Historical"), "posted-call": ("曾发布公告，当前状态待核实", "Published call; confirm current status"), "unverified-intake": ("接收状态未核实", "Intake unverified")}
SCOPES = {"stroke-specific": ("卒中专门", "Stroke-specific"), "stroke-inclusive": ("包含卒中", "Includes stroke"), "general-support": ("一般支持", "General support")}
LEGAL = {
    "registered_name": ("登记名称", "Registered name"), "credit_code": ("统一社会信用代码", "Unified social credit code"),
    "registration_authority": ("登记管理机关", "Registration authority"), "supervisory_authority": ("业务主管单位", "Supervisory authority"),
    "charity_recognition": ("慈善组织认定", "Charitable recognition"), "public_fundraising": ("公开募捐资格", "Public fundraising eligibility"),
    "foreign_participation": ("境外参与", "Foreign participation"), "registry_url": ("登记来源", "Registry source"),
}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def collect(rows):
    records = [r for r in rows if "directory" in r]
    ids = {r["id"] for r in records}
    if len(ids) != len(records):
        raise ValueError("Duplicate directory ID")
    for row in records:
        d = row["directory"]
        if not SLUG.fullmatch(row["id"]):
            raise ValueError("Invalid directory ID")
        for key, values in (("kind", KINDS), ("record_type", TYPES), ("status", STATUSES), ("source_scope", SCOPES)):
            if d[key] not in values:
                raise ValueError(f"Invalid {key} for {row['id']}")
        for key in ("provinces", "services", "conditions", "disabilities", "aliases"):
            if not isinstance(d[key], list) or not all(isinstance(v, str) for v in d[key]):
                raise ValueError(f"Invalid list {key}")
        if any(v not in PROVINCES for v in d["provinces"]):
            raise ValueError(f"Unknown province: {row['id']}")
        if d.get("parent_id") and (d["parent_id"] not in ids or d["parent_id"] == row["id"]):
            raise ValueError(f"Invalid directory parent: {row['id']}")
    return records


def route(lang, suffix=""):
    return ("/en/" if lang == "en" else "/") + "organizations/" + suffix


def shell(lang, title, body, suffix="", indexable=False, listing=False):
    en = lang == "en"
    t = lambda zh, eng: eng if en else zh
    home = "/en/" if en else "/"
    scripts = '<script src="/assets/organizations.js" defer></script>' if listing else ""
    robots = "" if indexable else '<meta name="robots" content="noindex,follow">'
    desc = t("卒中机构、项目和服务的公开来源与适用范围。", "Public sources and scope of stroke-related organizations, programs and services.")
    return f"""<!doctype html><html lang="{t('zh-CN','en')}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | {t('中文卒中资源库','Chinese Stroke Resources')}</title>
<meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{DOMAIN}{route(lang,suffix)}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}{route('zh',suffix)}">
<link rel="alternate" hreflang="en" href="{DOMAIN}{route('en',suffix)}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{route('zh',suffix)}">
<link rel="icon" href="/assets/stroke-technology-icon.png"><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/organizations.css">{BRAND_STYLE}{scripts}</head>
<body><a class="skip" href="#main">{t('跳到内容','Skip to content')}</a>
<header><div class="shell bar"><a class="brand" href="{home}"><span class="brand-mark"><img width="36" height="36" src="/assets/stroke-technology-icon.png" alt=""></span>Stroke Technology</a>
<nav aria-label="{t('导航','Navigation')}"><a href="{home}">{t('资源库','Resource library')}</a><a href="{route(lang)}">{t('机构与公益','Directory')}</a>
<a lang="{t('en','zh-CN')}" href="{route(t('en','zh'),suffix)}">{t('English','中文')}</a></nav></div></header>
<aside class="emergency"><div class="shell"><strong>{t('疑似卒中：中国大陆立即拨打 120。','Suspected stroke in mainland China: call 120 immediately.')}</strong> {t('即使症状缓解，也要立即求助。','Even if symptoms improve.')}</div></aside>
<main class="shell org-page" id="main">{body}</main><footer class="shell">{t('项目收录不代表转介、临床认可或资格。','Listing does not imply referral, clinical endorsement or eligibility.')}{socials_and_products(lang)}</footer></body></html>"""


def detail(row, lang):
    en = lang == "en"
    i = int(en)
    t = lambda zh, eng: eng if en else zh
    d = row["directory"]
    title = row["title_en" if en else "title_zh"]
    other = row["title_zh" if en else "title_en"]
    def fields(entries):
        return "".join(f'<div><dt>{e(label)}</dt><dd>{value}</dd></div>' for label, value in entries)

    legal = d.get("legal") or {}
    unknown = t("未核实", "Not verified")
    legal_fields = []
    for key, labels in LEGAL.items():
        value = legal.get(key)
        shown = e(str(value)) if value is not None else unknown
        if key == "registry_url" and isinstance(value, str) and urlsplit(value).scheme == "https" and urlsplit(value).hostname:
            shown = f'<a href="{e(value,quote=True)}">{t("查看登记来源","Open registry source")}</a>'
        legal_fields.append((labels[i], shown))
    parent = d.get("parent_id")
    parent_name = d.get("parent_name") or parent
    operator = (f'<a href="{route(lang,parent + "/")}">{e(parent_name)}</a>' if parent else e(parent_name or unknown))
    showlist = lambda key: e(", ".join(d[key])) if d[key] else unknown
    area = e(" · ".join(PROVINCES[p][i] for p in d["provinces"]) or row["jurisdiction"])
    return title, f"""<p><a href="{route(lang)}">{t('返回目录','Back to directory')}</a></p>
<section class="hero org-hero"><div><p class="eyebrow">{TYPES[d['record_type']][i]} · {KINDS[d['kind']][i]}</p><h1>{e(title)}</h1><p>{e(other)}</p></div></section>
<p class="org-note">{e(row["scope_note"])}</p>
<p><a class="primary" href="{e(row['url'],quote=True)}">{t('查看原始来源','Open original source')} ↗</a></p>
<section class="org-detail"><h2>{t('范围和可用性','Scope and availability')}</h2><dl>{fields([
(t('地区','Area'),area),(t('接收状态','Status'),STATUSES[d['status']][i]),(t('卒中范围','Stroke scope'),SCOPES[d['source_scope']][i]),
(t('上级或运营方','Parent or operator'),operator),(t('服务分类','Services'),showlist('services')),
(t('疾病分类','Conditions'),showlist('conditions')),(t('残障分类','Disabilities'),showlist('disabilities')),
(t('来源核查日期','Source checked'),e(row['checked']))
])}</dl></section>
<section class="org-detail"><h2>{t('登记与参与核查','Registration and participation checks')}</h2>
<p>{t('未核实不代表没有资格，也不表示获准募捐或接受境外参与。','Not verified does not mean ineligible or establish permission to fundraise or accept foreign participation.')}</p><dl>{fields(legal_fields)}</dl></section>"""


def listing(records, lang):
    i = int(lang == "en")
    t = lambda zh, eng: eng if i else zh
    title = t("中国卒中机构、项目与服务", "China stroke organizations, programs and services")
    cards = []
    for row in records:
        d = row["directory"]
        label = row["title_en" if i else "title_zh"]
        area = " · ".join(PROVINCES[p][i] for p in d["provinces"]) or row["jurisdiction"]
        search = " ".join([row["title_zh"],row["title_en"],area,d["pinyin"],*d["aliases"],*d["services"],*d["conditions"],*d["disabilities"]])
        cards.append(f'<article class="source org-record" data-kind="{d["kind"]}" data-province="{e(" ".join(d["provinces"]),quote=True)}" data-service="{e(" ".join(d["services"]),quote=True)}" data-search="{e(search,quote=True)}"><p class="org-meta">{TYPES[d["record_type"]][i]} · {KINDS[d["kind"]][i]} · {e(area)}</p><h2><a href="{route(lang,row["id"]+"/")}">{e(label)}</a></h2><p>{e(row["scope_note"])}</p><p class="org-meta">{STATUSES[d["status"]][i]}</p></article>')
    def options(pairs):
        return "".join(f'<option value="{e(key,quote=True)}">{e(label)}</option>' for key,label in pairs)
    services = sorted({v for r in records for v in r["directory"]["services"]})
    def select(key, label, pairs):
        return f'<div><label for="org-{key}">{label}</label><select id="org-{key}"><option value="">{t("全部","All")}</option>{options(pairs)}</select></div>'
    def count(province):
        return sum(province in r["directory"]["provinces"] for r in records)
    coverage = "".join(f'<tr><th scope="row">{e(label[i])}</th><td>{count(key)}</td></tr>' for key,label in PROVINCES.items())
    return title, f"""<section class="hero org-hero"><div><p class="eyebrow">{t('可核实的公开来源','Source-backed directory')}</p><h1>{title}</h1>
<p>{t('区分机构、项目与服务。历史活动、公开介绍和募捐资格不是一回事。','Organizations, programs and services are distinct. Past events, public information and fundraising eligibility are not interchangeable.')}</p></div></section>
<p><a href="/data/organizations.json">JSON</a> · <a href="/data/organizations.csv">CSV</a></p>
<div class="org-filters" id="org-filters" hidden>
<div><label for="org-query">{t('搜索（不要输入个人信息）','Search (no personal details)')}</label><input type="search" id="org-query" maxlength="120" autocomplete="off"></div>
{select("province",t("省级地区","Province-level area"),[(k,v[i]) for k,v in PROVINCES.items()])}
{select("kind",t("机构类型","Type"),[(k,v[i]) for k,v in KINDS.items()])}
{select("service",t("服务分类","Service"),[(x,x.replace("-"," ")) for x in services])}
</div>
<p data-empty="{t('未找到匹配记录。','No matching records.')}" id="org-count" role="status">{len(records)} {t('条目录记录','directory records')}</p>
<div class="source-grid">{"".join(cards)}</div>
<details class="org-coverage"><summary>{t('31 个省级地区收录情况','Directory coverage in 31 areas')}</summary>
<p>{t('仅统计明确归属的记录。全国性记录不计入省级统计；零不表示没有服务。','Counts include explicit provincial assignments only. Nationwide records are excluded; zero does not mean services are absent.')}</p>
<table><thead><tr><th scope="col">{t('地区','Area')}</th><th scope="col">{t('记录','Records')}</th></tr></thead><tbody>{coverage}</tbody></table></details>"""


def build(out, rows, indexable=False):
    records = collect(rows)
    included = []
    for lang in ("zh","en"):
        title, body = listing(records, lang)
        index_paths = [("", title, body, True)]
        for row in records:
            title, body = detail(row, lang)
            index_paths.append((row["id"] + "/", title, body, False))
        for suffix, title, body, is_listing in index_paths:
            url = route(lang,suffix)
            dest = out / url.strip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Refuse to index unreviewed individual records; index only both directory landing pages on opt-in.
            selected = indexable and bool(records) and is_listing
            dest.write_text(shell(lang,title,body,suffix,selected,is_listing),encoding="utf-8")
            if selected:
                included.append(DOMAIN + url)
    (out / "data/organizations.json").write_text(json.dumps({"scope":"Observed public source records; not coverage, eligibility or intake", "records":records}, ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (out / "data/organizations.csv").open("w",encoding="utf-8-sig",newline="") as handle:
        writer = csv.writer(handle)
        outer = ("id","title_zh","title_en","jurisdiction","url","checked","scope_note")
        inner = ("kind","record_type","status","source_scope","provinces","services","conditions","disabilities","aliases","pinyin","parent_id","parent_name")
        writer.writerow(outer+inner+tuple(LEGAL))
        def cell(value):
            raw = "; ".join(value) if isinstance(value,list) else "" if value is None else str(value)
            return "'" + raw if raw.lstrip().startswith(("=","+","-","@")) else raw
        for row in records:
            d=row["directory"]
            writer.writerow([cell(row[k]) for k in outer]+[cell(d[k]) for k in inner]+[cell((d.get("legal") or {}).get(k)) for k in LEGAL])
    return included
