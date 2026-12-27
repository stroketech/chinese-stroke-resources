"""Bilingual, no-form benefit navigation built from public policy records."""
import benefit_dates
from html import escape
from pathlib import Path
from datetime import date
import json
import re
from site_brand import BRAND_STYLE, page_metadata

PATH = "benefits/"
DOMAIN = "https://china.stroke.tools"
REPO = "https://github.com/stroketech/chinese-stroke-resources"
FIELDS = {"region":("地区","Jurisdiction"),"title":("事项","Route"),"recipient":("谁获益或收款","Who benefits or gets paid"),"form":("支持形式","Type of support"),
          "criteria":("先核对资格","Check first"),"start":("去哪问、怎么开始","Where to start"),"limit":("不要误解","Limits")}
STATUS = {"collection":("集中缴费 · 非待遇期限","Premium collection only · check coverage separately"),
          "framework":("公布框架 · 核对地方执行","Published framework · check local rules"),
          "local-rule":("地方规则 · 核对现行版本","Local rule · confirm current terms"),
          "dated":("历史说明或试点 · 当前待核","Dated example or pilot · current intake unverified"),
          "rollout":("分批推进 · 不是受理通知","Phased rollout · not an intake notice"),
          "time-limited":("原政策限期 · 核对有效期","Time-limited · verify validity")}
LANES = {"survivor":("卒中康复者可查询的支持","Support for stroke survivors"),"caregiver":("家庭照护者可查询的支持","Support for family caregivers")}

def validate(payload,sources):
    if set(payload)!={"schema_version","scope","checked","routes"} or payload["schema_version"]!=1 or payload["scope"]!="mainland-china":
        raise ValueError("Invalid benefits data header")
    date.fromisoformat(payload["checked"])
    ids=set()
    routes=payload["routes"]
    for r in routes:
        key=r["id"]
        if (set(r)!=set(FIELDS)|{"id","lane","status","sources"} or key in ids or not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*",key) or
            r["lane"] not in LANES or r["status"] not in STATUS or not r["sources"] or len(r["sources"])!=len(set(r["sources"]))):
            raise ValueError(f"Invalid benefit route {key}")
        for f in FIELDS:
            if set(r[f])!={"zh","en"} or not all(isinstance(v,str) and v.strip() for v in r[f].values()):
                raise ValueError(f"Missing bilingual field {key}/{f}")
        for sid in r["sources"]:
            if sid not in sources or sources[sid]["category"]!="benefits":
                raise ValueError(f"Unknown benefit source {key}/{sid}")
        if r["status"] in ("time-limited", "collection"):
            expected = "collection" if r["status"] == "collection" else "voucher"
            if benefit_dates.END.get(r["sources"][0], (None, None))[1] != expected:
                raise ValueError(f"Missing or mismatched primary deadline for {key}")
        ids.add(key)
    return routes

def render(lang, payload, sources, now=None):
    routes=validate(payload,sources)
    i = int(lang=="en")
    t=lambda zh,en:(zh,en)[i]
    root=t("/","/en/")
    other=t("/en/","/")
    title=t("中国卒中照护福利与补贴","Stroke benefits and caregiver support in China")
    desc=t("分清参保人、家属与服务机构谁获益。按项目查询医保、失能评估、残疾人补贴、护理假、亲情照护和喘息服务。",
           "See who receives each benefit and where to ask about stroke rehabilitation bills, disability subsidies, long-term care insurance, family caregiver leave and respite.")
    def source(sid):
        s=sources[sid]
        return f'<li><a href="{escape(s["url"],quote=True)}">{escape(s["title_"+lang])} ↗</a><small>{escape(s["checked"])}</small></li>'
    def section(lane):
        relevant=[r for r in routes if r["lane"]==lane]
        index="".join(f'<li><a href="#{r["id"]}">{escape(r["title"][lang])}</a></li>' for r in relevant)
        cards=[]
        for r in relevant:
            pairs="".join(f"<dt>{label[i]}</dt><dd>{escape(r[key][lang])}</dd>" for key,label in FIELDS.items() if key not in ("region","title"))
            status = STATUS[r["status"]][i]
            if r["status"] in ("time-limited", "collection", "dated"):
                label = benefit_dates.route_notice(r, lang, now)
                status = label if r["status"] == "dated" else f"{status} · {label}"
            cards.append(f'<article class="bn-card" id="{r["id"]}"><p class="bn-status">{status}</p><h3>{escape(r["title"][lang])}</h3><p>{escape(r["region"][lang])}</p><dl>{pairs}</dl><h4>{t("官方来源","Official sources")}</h4><ul class="bn-sources">{"".join(source(sid) for sid in r["sources"])}</ul></article>')
        return f'<section id="{lane}"><h2>{LANES[lane][i]}</h2><ul class="bn-index">{index}</ul><div class="bn-grid">{"".join(cards)}</div></section>'
    return f'''<!doctype html><html lang="{t("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · {t("中文卒中资源库","Chinese Stroke Resources")}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN+root+PATH}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}/{PATH}"><link rel="alternate" hreflang="en" href="{DOMAIN}/en/{PATH}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/{PATH}">
<link rel="icon" href="/assets/stroke-technology-icon.png">{page_metadata(lang,title,desc,DOMAIN+root+PATH)}{BRAND_STYLE}
<link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/benefits.css">{benefit_dates.SCRIPT}</head><body>
<a class="skip" href="#main">{t("跳到正文","Skip to content")}</a><header class="shell bn-nav"><a href="{root}">‹ {t("资源首页","Resource home")}</a><a href="{root}next-steps/">{t("出院后下一步","After discharge")}</a><a href="{other+PATH}" lang="{t("en","zh-CN")}">{t("English","中文")}</a></header>
<main id="main" class="shell bn-main">
<p class="bn-emergency"><strong>{t("在中国大陆疑似卒中？立即拨打 ","Suspected stroke in mainland China? Call ")}<a href="tel:120">120</a>{t("。",".")}</strong> {t("即使症状缓解，不要等医保手续。","Even if symptoms improve, do not wait for insurance paperwork.")}</p>
<p class="eyebrow">{t("中国大陆 · 公开办事资料","Mainland China · public benefits navigation")}</p>
<h1>{title}</h1><p>{desc}</p><p class="bn-note">{t("日期按北京时间计算，来源核查日不代表受理日。卒中诊断不等于获补。先核对实际参保地、户籍地、照护地址和评估。此页不判定资格、不收集个人资料。","Dates use China time. Source check dates do not confirm intake. A stroke diagnosis does not automatically qualify anyone. Check insurance region, household registration, care address and evaluation. This page does not decide eligibility or collect personal information.")}</p>
<nav aria-label="{t("选择要了解的支持","Find the type of support you need")}"><ul class="bn-jump"><li><a href="#survivor">{LANES["survivor"][i]}</a></li><li><a href="#caregiver">{LANES["caregiver"][i]}</a></li><li><a href="#confirm">{t("打电话前准备","Before you call")}</a></li></ul></nav>
{section("survivor")}{section("caregiver")}
<section id="confirm"><h2>{t("向经办机构问四件事","Four questions for the local office")}</h2><ol>
<li>{t("现在受不受理？参保地、户籍地和居住地不同，去哪里办？","Is intake open now? Which office handles it if insurance, registration and residence are in different places?")}</li>
<li>{t("需要哪种证明或评估？已做过的评估能否使用？可否线下或代办？","Which assessment or documents are required? Is existing evidence accepted, and is there an offline or proxy route?")}</li>
<li>{t("谁收到资金：本人、家属、雇员还是服务机构？属于现金、抵扣、工资还是服务？","Who actually gets the money: the survivor, relative, employee or provider? Is it cash, a credit, wages or a service?")}</li>
<li>{t("使用之前要审批吗？能否和现有待遇同时领取？","Is preapproval needed, and can it be combined with existing benefits?")}</li></ol>
<p>{t("仅向确认为官方或正式经办的渠道提交所需资料。不要把身份证、社保卡、病历和银行资料贴到 GitHub 或群聊。","Share only required documents through official or authorized channels. Do not post IDs, insurance cards, medical records or bank information on GitHub or in group chats.")}</p></section>
</main><footer class="shell bn-nav"><a href="{REPO}/blob/main/guides/benefits/caregiver-survivor-routes.md">{t("GitHub 双语指南与证据说明","GitHub bilingual guide and evidence notes")}</a><a href="{root}categories/benefits/">{t("按政策查看来源","Browse all policy sources")}</a><a href="/data/stroke-benefits.json">{t("下载公开数据 (JSON)","Public data (JSON)")}</a></footer></body></html>'''

def markdown(payload,sources):
    routes=validate(payload,sources)
    results=["# 中国卒中照护福利与补贴 / Stroke benefits and caregiver support in China","",
             f"**日期复核 / Date review: {payload['checked']} · 中国大陆 / Mainland China.**",
             "", "这是公开政策导航，不判定个体资格。疑似卒中：在中国大陆立即拨打120。 / Public policy navigation, not eligibility advice. For suspected stroke in mainland China, call 120 immediately.",
             "", "不要把补贴、服务采购、家庭照护报酬、机构拨款和雇主支付的护理假工资混为一谈。 / Distinguish subsidies, service purchases, caregiver compensation, provider funding and employer-paid leave.",
             "", "[中文网站](https://china.stroke.tools/benefits/) · [English website](https://china.stroke.tools/en/benefits/) · [数据 / Records](caregiver-survivor-routes.json) · [更多地区 / More local pathways](local-pathways.md)",""]
    for lane,labels in LANES.items():
        results += ["## "+" / ".join(labels),""]
        for r in routes:
            if r["lane"]!=lane:
                continue
            results += [f"### {r['title']['zh']} / {r['title']['en']}","",
                        " · ".join((" / ".join(r["region"].values())," / ".join(STATUS[r["status"]]))),""]
            for field in ("recipient","form","criteria","start","limit"):
                results.append("- **"+" / ".join(FIELDS[field])+":** "+" / ".join(r[field].values()))
            results.append("- **官方来源 / Official sources:** "+" · ".join(f"[{sources[key]['title_zh']}]({sources[key]['url']})" for key in r["sources"]))
            results.append("")
    results += ["## 如何补充来源 / How to fill gaps","",
                "Verify the official jurisdiction, version/effective date, intake availability, applicant, beneficiary, payee, payment form, eligibility, offline/proxy route and limits. A draft, procurement, pilot or provider grant is not a family entitlement. Record missing fields instead of inferring coverage; never include personal data.",
                "", "补充地方记录时，先核对正式发布机关、有效期、是否受理、申请者、受益人、收款人、形式、条件、线下及代办方式和限制。草案、采购、试点和机构补助不是家庭权益。未知处明确留空，请勿上传任何个人信息。",""]
    return "\n".join(results)

def build(out:Path, payload, catalog):
    sources={r["id"]:r for r in catalog}
    validate(payload,sources)
    urls=[]
    for lang,prefix in (("zh",""),("en","en/")):
        path=out/(prefix+PATH)/"index.html"
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(render(lang,payload,sources),encoding="utf-8")
        urls.append(DOMAIN+"/"+prefix+PATH)
    used=set(sid for r in payload["routes"] for sid in r["sources"])
    public=dict(payload, sources={sid:{key:sources[sid][key] for key in ("title_zh","title_en","url","checked")} for sid in sorted(used)})
    (out/"data/stroke-benefits.json").write_text(json.dumps(public,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return urls
