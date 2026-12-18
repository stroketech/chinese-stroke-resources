"""Static bilingual directory of observed stroke-related sources."""
from site_brand import BRAND_STYLE, socials_and_products
import csv
import json
import preferences
import re
from html import escape as e
from urllib.parse import urlsplit
from geography import NATIONAL, PROVINCES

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
FACET_LABELS = {
  "accessible-transport": [
    "无障碍交通",
    "Accessible transport"
  ],
  "assistive-devices": [
    "辅助器具",
    "Assistive devices"
  ],
  "assistive-technology": [
    "辅助技术",
    "Assistive technology"
  ],
  "caregiver-education": [
    "照护者教育",
    "Caregiver education"
  ],
  "caregiver-support": [
    "照护者支持",
    "Caregiver support"
  ],
  "clinical-care": [
    "临床照护",
    "Clinical care"
  ],
  "community-rehabilitation": [
    "社区康复",
    "Community rehabilitation"
  ],
  "disability-certification": [
    "残疾评定",
    "Disability certification"
  ],
  "disability-support": [
    "残障支持",
    "Disability support"
  ],
  "discharge-support": [
    "出院支持",
    "Discharge support"
  ],
  "dysphagia-support": [
    "吞咽困难支持",
    "Dysphagia support"
  ],
  "education": [
    "教育",
    "Education"
  ],
  "employment": [
    "就业",
    "Employment"
  ],
  "financial-assistance": [
    "经济援助",
    "Financial assistance"
  ],
  "home-rehabilitation": [
    "居家康复",
    "Home rehabilitation"
  ],
  "legal-support": [
    "法律支持",
    "Legal support"
  ],
  "medical-social-work": [
    "医务社工",
    "Medical social work"
  ],
  "peer-support": [
    "病友互助",
    "Peer support"
  ],
  "psychosocial-support": [
    "心理社会支持",
    "Psychosocial support"
  ],
  "rehabilitation": [
    "康复",
    "Rehabilitation"
  ],
  "research": [
    "研究",
    "Research"
  ],
  "rural-support": [
    "乡村支持",
    "Rural support"
  ],
  "speech-language": [
    "言语与语言",
    "Speech and language"
  ],
  "swallowing": [
    "吞咽",
    "Swallowing"
  ],
  "training": [
    "培训",
    "Training"
  ],
  "vision-access": [
    "视觉无障碍",
    "Vision accessibility"
  ],
  "volunteering": [
    "志愿服务",
    "Volunteering"
  ],
  "cerebral-venous-disease": [
    "脑静脉疾病",
    "Cerebral venous disease"
  ],
  "stroke": [
    "卒中",
    "Stroke"
  ],
  "aphasia": [
    "失语症",
    "Aphasia"
  ],
  "cognitive-impairment": [
    "认知障碍",
    "Cognitive impairment"
  ],
  "dysarthria": [
    "构音障碍",
    "Dysarthria"
  ],
  "dysphagia": [
    "吞咽困难",
    "Dysphagia"
  ],
  "motor-impairment": [
    "运动障碍",
    "Motor impairment"
  ],
  "spatial-neglect": [
    "空间忽略",
    "Spatial neglect"
  ]
}

def facet_label(key, i):
    return FACET_LABELS.get(key, (key, key.replace("-", " ")))[i]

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


def shell(lang, title, body, suffix="", indexable=False, listing=False, source=None):
    en = lang == "en"
    t = lambda zh, eng: eng if en else zh
    home = "/en/" if en else "/"
    scripts = '<script src="/assets/search.js" defer></script><script src="/assets/organizations.js" defer></script>' + preferences.ASSET if listing else ""
    robots = "" if indexable else '<meta name="robots" content="noindex,follow">'
    desc = t("卒中机构、项目和服务的公开来源与适用范围。", "Public sources and scope of stroke-related organizations, programs and services.")
    if source:
        d = source["directory"]
        area = " · ".join(PROVINCES[x][int(en)] for x in d["provinces"]) or source["jurisdiction"]
        desc = t(f"{title}：{area}。{STATUSES[d['status']][0]}，请查看原始来源、核查日期及适用范围。",
                 f"{title} in {area}. {STATUSES[d['status']][1]}; check the original source, date and documented scope.")
    canonical = DOMAIN + route(lang, suffix)
    schema = {"@context":"https://schema.org", "@type":"CollectionPage" if listing else "WebPage",
              "name":title, "url":canonical, "description":desc, "inLanguage": t("zh-CN","en")}
    if source:
        schema["citation"] = source["url"]
    jsonld = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html><html lang="{t('zh-CN','en')}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | {t('中文卒中资源库','Chinese Stroke Resources')}</title>
<meta name="description" content="{e(desc)}">{robots}
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}"><meta property="og:site_name" content="Chinese Stroke Resources"><meta property="og:locale" content="{t('zh_CN','en_US')}">
<meta name="twitter:card" content="summary"><script type="application/ld+json">{jsonld}</script>
<link rel="canonical" href="{DOMAIN}{route(lang,suffix)}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}{route('zh',suffix)}">
<link rel="alternate" hreflang="en" href="{DOMAIN}{route('en',suffix)}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{route('zh',suffix)}">
<link rel="icon" href="/assets/stroke-technology-icon.png"><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/organizations.css">{BRAND_STYLE}{scripts}</head>
<body><a class="skip" href="#main">{t('跳到内容','Skip to content')}</a>
<header><div class="shell bar"><a class="brand" href="{home}"><span class="brand-mark"><img width="36" height="36" src="/assets/stroke-technology-icon.png" alt=""></span>Stroke Technology</a>
<nav aria-label="{t('导航','Navigation')}"><a href="{home}">{t('资源库','Resource library')}</a><a href="{route(lang)}">{t('机构与公益','Directory')}</a>
<a lang="{t('en','zh-CN')}" href="{route(t('en','zh'),suffix)}">{t('English','中文')}</a>{preferences.controls(lang) if listing else ''}</nav></div></header>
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
    showlist = lambda key: e(", ".join(facet_label(x, i) for x in d[key])) if d[key] else unknown
    area = e(" · ".join(PROVINCES[p][i] for p in d["provinces"]) or row["jurisdiction"])
    return title, f"""<p><a href="{route(lang)}">{t('返回目录','Back to directory')}</a></p>
<section class="hero org-hero"><div><p class="eyebrow">{TYPES[d['record_type']][i]} · {KINDS[d['kind']][i]}</p><h1>{e(title)}</h1><p lang="{t('en','zh-CN')}">{e(other)}</p></div></section>
<div class="org-note"><p class="org-status">{STATUSES[d['status']][i]}</p><p>{e(row["scope_note"])}</p>
<p class="org-meta">{e(row["evidence_type"])} · {e(urlsplit(row["url"]).hostname or "")}</p></div>
<p><a class="primary" href="{e(row['url'],quote=True)}">{t('查看原始来源','Open original source')} ↗</a></p>
<section class="org-detail"><h2>{t('范围和可用性','Scope and availability')}</h2><dl>{fields([
(t('地区','Area'),area),(t('接收状态','Status'),STATUSES[d['status']][i]),(t('卒中范围','Stroke scope'),SCOPES[d['source_scope']][i]),
(t('上级或运营方','Parent or operator'),operator),(t('服务分类','Services'),showlist('services')),
(t('疾病分类','Conditions'),showlist('conditions')),(t('残障分类','Disabilities'),showlist('disabilities')),
(t('来源核查日期','Source checked'),e(row['checked'])),(t('来源发布日期','Source published'),e(row.get('published') or unknown))
])}</dl></section>
<section class="org-detail"><h2>{t('登记与参与核查','Registration and participation checks')}</h2>
<p>{t('未核实不代表没有资格，也不表示获准募捐或接受境外参与。','Not verified does not mean ineligible or establish permission to fundraise or accept foreign participation.')}</p><dl>{fields(legal_fields)}</dl></section>"""


def listing(records, lang):
    i = int(lang == "en")
    t = lambda zh, eng: eng if i else zh
    title = t("中国卒中机构、项目与服务", "China stroke organizations, programs and services")
    cards = []
    fields = {"province":"provinces","kind":"kind","service":"services","recordType":"record_type",
              "status":"status","condition":"conditions","disability":"disabilities","scope":"source_scope"}
    for row in records:
        d = row["directory"]
        label = row["title_en" if i else "title_zh"]
        area = " · ".join(PROVINCES[k][i] for k in d["provinces"]) or row["jurisdiction"]
        areas = [name for k in d["provinces"] for name in PROVINCES[k]]
        tags = [*d["services"], *d["conditions"], *d["disabilities"]]
        translated = [facet_label(tag, lang_index) for tag in tags for lang_index in (0, 1)]
        search = " ".join([row["title_zh"], row["title_en"], row["jurisdiction"], *areas, d["pinyin"], *d["aliases"], *tags, *translated])
        attrs = []
        for attr, key in fields.items():
            value = d[key]
            data_name = "record-type" if attr == "recordType" else attr
            attrs.append(f'data-{data_name}="{e(" ".join(value) if isinstance(value, list) else value, quote=True)}"')
        dest = route(lang,row["id"]+"/")
        site = urlsplit(row["url"]).hostname or ""
        labels = "".join(f'<span class="tag">{e(facet_label(tag, i))}</span>' for tag in d["services"][:3])
        cards.append(f"""<article class="source org-record" {" ".join(attrs)} data-search="{e(search,quote=True)}"
data-pref-category="{e(row['category'])}" data-pref-provinces="{e(' '.join(d['provinces']))}"
data-pref-national="{int(row["jurisdiction"] in NATIONAL)}">
<p class="org-meta">{TYPES[d["record_type"]][i]} · {KINDS[d["kind"]][i]} · {e(area)}</p>
<h2><a href="{dest}">{e(label)}</a></h2><p class="org-status">{STATUSES[d['status']][i]}</p>
<p>{e(row["scope_note"])}</p><div class="org-tags">{labels}</div>
<p class="org-evidence">{e(site)} · {t('来源核查','Source checked')} <time datetime="{e(row['checked'])}">{e(row['checked'])}</time></p>
<div class="source-actions"><a href="{dest}" aria-label="{e(t('查看详情：','Read details: ') + label)}">{t('查看详情','Read details')}</a>
<a href="{e(row['url'],quote=True)}" aria-label="{e(t('原始来源：','Original source: ') + label)}">{t('原始来源','Original source')} ↗</a></div></article>""")
    def options(pairs):
        return "".join(f'<option value="{e(key,quote=True)}">{e(label)}</option>' for key,label in pairs)
    def select(facet, label, pairs):
        return f'<div><label for="org-{facet}">{label}</label><select id="org-{facet}" data-facet="{facet}"><option value="">{t("全部","All")}</option>{options(pairs)}</select></div>'
    def known(field):
        unique = {v for r in records for v in r["directory"][field]}
        return sorted(((k, facet_label(k, i)) for k in unique), key=lambda pair: pair[1].casefold())
    results_pattern = t("显示 {shown} / {total} 条目录记录", "Showing {shown} of {total} directory records")
    def count(province):
        return sum(province in r["directory"]["provinces"] for r in records)
    counts = {key:count(key) for key in PROVINCES}
    peak = max(1, max(counts.values(), default=0))
    coverage = "".join(
        f'<tr><th scope="row">{e(label[i])}</th><td class="org-chart-cell"><span>{counts[key] if counts[key] else t("未收录","Not listed")}</span>'
        f'<meter class="org-meter" min="0" max="{peak}" value="{counts[key]}" aria-hidden="true"></meter></td></tr>'
        for key,label in PROVINCES.items()
    )
    return title, f"""<section class="hero org-hero"><div><p class="eyebrow">{t('可核实的公开来源','Source-backed directory')}</p><h1>{title}</h1>
<p>{t('区分机构、项目与服务。历史活动、公开介绍和募捐资格不是一回事。','Organizations, programs and services are distinct. Past events, public information and fundraising eligibility are not interchangeable.')}</p></div></section>
<p><a href="/data/organizations.json">JSON</a> · <a href="/data/organizations.csv">CSV</a></p>
<div class="org-filters" id="org-filters" hidden>
<div class="org-query"><label for="org-query">{t('搜索目录','Search the directory')}</label><input type="search" id="org-query" maxlength="120" autocomplete="off" aria-describedby="org-query-help" placeholder="{t('例如：失语、吞咽困难、广东','e.g. aphasia, home rehab, Guangdong')}">
<small id="org-query-help">{t('支持中文、英文及部分拼音。请勿输入个人信息。','Search in Chinese, English or supported pinyin. Do not enter personal information.')}</small></div>
{select("province",t("省级地区","Province-level area"),[(k,v[i]) for k,v in PROVINCES.items()])}
{select("service",t("服务分类","Service"),known("services"))}
<button id="org-reset" type="button">{t("清除全部","Clear all")}</button>
<details id="org-more" class="org-advanced"><summary>{t("更多筛选","More filters")}</summary><div class="org-advanced-grid">
{select("recordType",t("记录类型","Record type"),[(k,v[i]) for k,v in TYPES.items()])}
{select("kind",t("机构类别","Organization kind"),[(k,v[i]) for k,v in KINDS.items()])}
{select("status",t("资料或接收状态","Information or intake status"),[(k,v[i]) for k,v in STATUSES.items()])}
{select("scope",t("卒中相关性","Stroke scope"),[(k,v[i]) for k,v in SCOPES.items()])}
{select("condition",t("疾病分类","Condition"),known("conditions"))}
{select("disability",t("功能障碍","Impairment"),known("disabilities"))}</div></details>
<div class="org-chips" id="org-chips" data-remove="{t('移除筛选：','Remove filter:')}" hidden></div>
</div>
{preferences.status(lang)}<p data-results="{e(results_pattern)}" id="org-count" role="status" aria-atomic="true">{len(records)} {t('条目录记录','directory records')}</p>
<div id="org-empty" class="org-note" hidden><p><strong>{t("没有匹配的目录记录","No matching directory records")}</strong></p><p>{t("可尝试其他关键词、省份或服务类别。没有记录不表示没有服务。","Try another keyword, province or service. Unlisted does not mean unavailable.")}</p><button type="button" id="org-empty-reset">{t("清除筛选","Clear filters")}</button></div>
<div class="source-grid">{"".join(cards)}</div>
<details class="org-coverage"><summary>{t('31 个省级地区收录情况','Directory coverage in 31 areas')}</summary>
<p>{t('条形图对比目录记录数，不代表服务能力。全国性记录不计入；未收录不表示没有服务。','Bars compare directory record counts, not care capacity. Nationwide records are excluded. Not listed does not mean no service.')}</p>
<table><thead><tr><th scope="col">{t('地区','Area')}</th><th scope="col">{t('记录','Records')}</th></tr></thead><tbody>{coverage}</tbody></table></details>"""


def build(out, rows, indexable=False):
    records = collect(rows)
    included = []
    for lang in ("zh","en"):
        title, body = listing(records, lang)
        index_paths = [("", title, body, True, None)]
        for row in records:
            title, body = detail(row, lang)
            index_paths.append((row["id"] + "/", title, body, False, row))
        for suffix, title, body, is_listing, source in index_paths:
            url = route(lang,suffix)
            dest = out / url.strip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Refuse to index unreviewed individual records; index only both directory landing pages on opt-in.
            selected = indexable and bool(records) and is_listing
            dest.write_text(shell(lang,title,body,suffix,selected,is_listing,source),encoding="utf-8")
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
