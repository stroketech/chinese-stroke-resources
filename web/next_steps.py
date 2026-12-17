"""Static bilingual navigation for incomplete post-discharge journeys."""
from html import escape
from site_brand import BRAND_STYLE, page_metadata

PATH = "next-steps/"
DOMAIN = "https://china.stroke.tools"
REPO = "https://github.com/stroketech/chinese-stroke-resources/blob/main/"
LOCAL = ("gx-cross-province", "gx-assistive-device-fitting", "gx-hardship-elder-nursing", "gx-ltc-rollout-check", "sz-eldercare-voucher-2026")
QUESTIONS = (
    ("no-plan", "没有书面出院计划", "I don’t have a written discharge plan",
     "联系出院病区，请其说明谁负责随访、去哪里复诊、哪些活动或饮食需要遵循团队的个别指示。请接收机构确认是否收到转诊资料。",
     "Contact the discharging ward. Ask who owns follow-up, where to go, and which activity or eating instructions are specific to you. Ask the receiving team whether it received the referral.",
     "guides/first-week-home.md"),
    ("no-local-results", "附近找不到康复服务", "I can’t find rehab near home",
     "先向出院团队索要下转联系人；再问社区卫生服务中心或乡镇卫生院是否能转介到县级康复医学科。问清是门诊、上门还是家庭病床，以及实际服务地址和等候时间。",
     "Ask the discharge team for a referral contact. Then ask your community health center or township clinic about referral to county-level rehabilitation. Confirm whether the service is clinic-based, home-based or a home medical bed, and ask where it is and how long the wait is.",
     "guides/care-directory.md"),
    ("communication", "沟通、吞咽或语言不匹配", "We need communication, swallowing or language support",
     "向医院咨询言语语言和吞咽服务是否分开，能否提供熟悉的语言、书面说明或图片辅助。请治疗团队明确饮食和用药方式；本页不提供吞咽训练或进食处方。",
     "Ask whether speech/language and swallowing are separate services, and request a familiar language, written instructions or picture support. Ask the care team to clarify instructions for eating, drinking and taking medicines; this page does not offer swallowing exercises or prescribe a diet.",
     "guides/languages.md"),
    ("no-price", "不知道项目能否报销", "I don’t know what insurance will cover",
     "先拿项目明细和费用估算。分别向接收医院医保办及参保地医保经办问项目、机构、备案和自费金额。目录收录或备案成功不等于报销。",
     "Get an itemized estimate. Ask the receiving hospital’s insurance desk and your home insurer about the exact services, provider, filing and out-of-pocket cost. A listing or completed filing does not guarantee reimbursement.",
     "guides/benefits.md"),
    ("no-app", "不会用小程序，或需要家属代办", "I can’t use the app or need help applying",
     "向经办窗口询问线下方式和本事项的代办要求。各项目要求不同；不要把身份证、病历或支付信息发到公开表单或群聊。",
     "Ask the service counter about an offline route and the proxy requirements for this specific program. Do not send identity documents, medical records or payment information in a public form or group chat.",
     "guides/benefits/local-pathways.md"),
    ("no-transport", "无法到院或没有照护人", "Travel or caregiver availability is a barrier",
     "告诉出院团队实际困难，请他们提出就近转介；向社区询问上门服务是否覆盖住址、能做哪些事、费用是多少。上门照护与家庭病床并不相同。",
     "Tell the discharge team what prevents travel or leaves a gap in care; ask about a closer referral. Ask the community provider whether it serves your address, what it can do, and what it costs. Home support and a home medical bed are different services.",
     "guides/benefits.md"),
)
CITIES = (
    ("河池", "Hechi", ("hechi-peoples-hospital-rehab", "hechi-third-hospital-rehab"),
     "医院介绍列出相关服务；请核对接诊、语言服务与费用。",
     "Hospital pages describe services; confirm intake, language support and fees."),
    ("来宾", "Laibin", ("laibin-peoples-hospital-rehab-roster",),
     "只核实到康复科名录；不能据此确认具体卒中项目。",
     "Only the department roster was verified; it does not establish specific stroke services."),
    ("钦州", "Qinzhou", ("qinzhou-second-hospital-stroke-network-history",),
     "只有历史服务网络证据；不能作为当前康复接诊依据。",
     "The evidence describes a historical network, not current rehabilitation intake."),
    ("防城港", "Fangchenggang", (),
     "本专题未核实可接诊的康复点。可向出院病区、社区卫生服务中心或乡镇卫生院咨询。",
     "No provider with verified rehab intake is listed in this guide. Ask the discharging ward, local community health center or township clinic."),
)

def render(lang, sources, benefits):
    en = lang == "en"
    t = lambda zh, english: english if en else zh
    root, alternate = ("/en/", "/") if en else ("/", "/en/")
    label = "title_en" if en else "title_zh"
    title = t("卒中出院后：下一步去哪问", "After stroke discharge: where to ask next")
    desc = t("当附近没有结果、医保未核实或需要线下代办时，找到一个可以落实的下一步。","Find a practical next step when local services, coverage or application routes are unclear.")
    official = lambda id: f'<a href="{escape(sources[id]["url"],quote=True)}">{escape(sources[id][label])} ↗</a>'
    jumps = "".join(f'<li><a href="#{key}">{t(zh,eng)}</a></li>' for key,zh,eng,*_ in QUESTIONS)
    options = "".join(f'<article class="ns-card" id="{key}"><h3>{t(zh,eng)}</h3><p>{t(zh_body,en_body)}</p><a href="{REPO+guide}">{t("阅读完整指南","Read the full guide")} ↗</a></article>'
                      for key,zh,eng,zh_body,en_body,guide in QUESTIONS)
    cities = "".join(f'<article class="ns-card"><h3>{t(zh,eng)}</h3><p>{t(zh_note,en_note)}</p>'
                     + ("<ul>" + "".join(f"<li>{official(id)}</li>" for id in ids) + "</ul>" if ids else '<a href="#no-local-results">'+t("没有本地结果怎么办","What to do without a local match")+"</a>") + "</article>"
                     for zh,eng,ids,zh_note,en_note in CITIES)
    cards = ""
    for id in LOCAL:
        b = benefits[id]
        warning = t("限期 · 原通告仅覆盖2026年；未核实续期。","Time limited: original notice covers 2026 only; renewal unverified.") if id.startswith("sz-") else t("地方实施进度 · 并非现可办理", "Rollout timeline, not confirmed intake") if id == "gx-ltc-rollout-check" else t("须向当地经办方核实","Verify with the responsible local office")
        cards += f'''<details class="ns-card" id="{id}"><summary>{escape(b[label])}</summary><p><strong>{warning}</strong></p>
        <dl>{''.join(f"<dt>{t(zh,eng)}</dt><dd>{escape(b[key].split(' / ',1)[-1 if en else 0])}</dd>" for key,zh,eng in (
            ('when','适用时期','Dates'),('criteria','先确认','Check first'),('documents','准备材料','What to prepare'),('channel','去哪办理','Where to start'),('limit','注意事项','Limits')))}</dl>
        <ul>{''.join(f'<li>{official(s)}</li>' for s in b['sources'])}</ul></details>'''
    return f'''<!doctype html><html lang="{t("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · {t("中文卒中资源库","Chinese Stroke Resources")}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN+root+PATH}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}/{PATH}"><link rel="alternate" hreflang="en" href="{DOMAIN}/en/{PATH}">
<link rel="icon" href="/assets/stroke-technology-icon.png">{page_metadata(lang,title,desc,DOMAIN+root+PATH)}{BRAND_STYLE}
<link rel="stylesheet" href="/assets/style.css"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/{PATH}"><link rel="stylesheet" href="/assets/next-steps.css"></head>
<body><a class="skip" href="#main">{t("跳到正文","Skip to content")}</a><header class="ns-nav shell"><a href="{root}">‹ {t("资源首页","Resource home")}</a><a href="{root}lite/">{t("省流模式","Low-data directory")}</a><a href="{alternate+PATH}" lang="{t("en","zh-CN")}">{t("English","中文")}</a></header>
<main id="main" class="shell ns-main"><aside class="ns-alert"><strong>{t("在中国大陆疑似卒中？立即拨打 ","Suspected stroke in mainland China? Call ")}<a href="tel:120">120</a>{t("。",".")}</strong> {t("即使症状缓解也不要等待；不要先找康复或办医保。","Even if symptoms improve, do not wait or look up rehab or insurance first.")}</aside>
<h1>{title}</h1><p>{desc}</p><p>{t("不需要登录、定位或填写个人信息。","No sign-in, location access or personal information required.")}</p>
<nav class="ns-jumps" aria-label="{t("跳到相关问题","Jump to your situation")}"><ul>{jumps}<li><a href="#guangxi">{t("广西服务线索","Guangxi leads")}</a></li><li><a href="#benefits">{t("医保与辅具入口","Insurance and device support")}</a></li></ul></nav>
<section><h2>{t("按遇到的问题找下一步","Start with what’s blocking you")}</h2><div class="ns-grid">{options}</div></section>
<section id="guangxi"><h2>{t("广西：哪些信息已经核实？","Guangxi: what’s been verified?")}</h2><p>{t("这是初步核查，不代表服务空缺、实时接诊或医疗推荐。","This is a partial audit, not a statement about service absence, live intake or medical recommendations.")}</p><div class="ns-grid">{cities}</div><a href="{root}provinces/guangxi/">{t("查看广西来源","Browse Guangxi sources")}</a></section>
<section id="benefits"><h2>{t("办事入口示例","Examples of support routes")}</h2><p>{t("以下不是资格判定；仅向官方渠道提供必要材料。","These are not eligibility decisions. Provide necessary documents only through official channels.")}</p><div class="ns-grid">{cards}</div></section>
</main><footer class="shell ns-nav"><a href="{root}contribute/">{t("提交缺失的公开来源","Suggest a missing public source")}</a></footer></body></html>'''

def build(out, catalog, rows):
    sources = {r["id"]:r for r in catalog}
    benefits = {r["id"]:r for r in rows}
    urls = []
    for lang, prefix in (("zh",""),("en","en/")):
        target = out / (prefix + PATH) / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(lang,sources,benefits),encoding="utf-8")
        urls.append(DOMAIN + "/" + prefix + PATH)
    return urls
