"""HTML-first contributor landing and a no-personal-data submission template."""
from html import escape
from site_brand import BRAND_STYLE, page_metadata, socials_and_products
import json
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/stroketech/chinese-stroke-resources"
DOMAIN = "https://china.stroke.tools"
FORM = "source-or-correction.md"
WARNING_ZH = "请勿提交病历、患者照片、联系方式、已填写的康复表格或其他个人信息。GitHub issue 为公开内容。"
WARNING_EN = "Do not include medical records, patient photos, contact details, completed recovery forms, or other personal information. GitHub issues are public."
TEMPLATE = """# 公开资源建议 / Public resource suggestion

- 资源名称、适用地区 / Resource name and jurisdiction:
- 原始公开链接、发布者和发布日期 / Original public URL, publisher and publication date:
- 核查日期 / Date checked:
- 来源支持的事实 / What the source supports:
- 适用范围、限制、不确定性 / Scope, limitations and uncertainty:
- 建议类别、需要的审核 / Proposed category and review needed:
- 现有来源编号（如有） / Existing source ID, if any:

请勿提供个人身份或患者信息。/ Leave out all personal or patient information.
"""
ROLES = [
 ("review","医护与康复专业人员","Clinicians and therapists","核查一段临床指引，标出需审阅的术语或风险。","Review one passage and flag language or safety concerns.","3"),
 ("care","卒中康复者与照护者","Survivors and caregivers","用虚构例子说明一条指引在哪里不够清楚。","Use a fictional example to show where a guide is unclear.","15"),
 ("translate","双语编辑与译者","Bilingual editors and translators","改进一个中英术语、标题或音频文字稿。","Improve one bilingual term, title or audio transcript.","15"),
 ("research","研究人员和学生","Researchers and students","核对原始研究、机构、年份和适用范围。","Verify a primary paper, affiliation, date and scope.","12"),
 ("build","开发者与设计师","Developers and designers","检查一个无障碍问题，或贡献可核实的开源工具。","Check one accessibility issue or source an open tool.","32"),
 ("community","社会组织与服务机构","Community and service organizations","提供一个面向公众且可以核验的本地服务入口。","Submit a verifiable public entry point for a local service.","7"),
]
def issue(title, body=None):
    params = {"template":FORM,"title":title}
    if body is not None:
        params["body"]=body
    return REPO+"/issues/new?"+urlencode(params)

def correction(row, permalink):
    body = f"""## 资源与地区 / Resource and jurisdiction
Public source ID: {row['id']}
Directory record: {permalink}

## 链接、发布者、日期 / URL, publisher and date
{row['url']}

## 可支持的事实及其局限 / Supported claim and limitation
What should change? Include a dated public source only.

## Proposed status / 建议状态
- [ ] Source correction or stale link
- [ ] Language, clinical or local-policy review needed

Do not include personal or patient information."""
    return issue("Source correction: "+row["id"],body)

def render(lang):
    en=lang=="en"
    tr=lambda zh,en_text: en_text if en else zh
    esc=lambda s:escape(str(s),quote=True)
    root="/en/" if en else "/"
    own=root+"contribute/"
    other="/contribute/" if en else "/en/contribute/"
    warn=tr(WARNING_ZH,WARNING_EN)
    title=tr("参与共建 | 中文卒中资源库","Contribute | Chinese Stroke Resources")
    cards=[]; role_nav=[]
    for slug,zh,en_name,zh_text,en_text,n in ROLES:
        label=tr(zh,en_name)
        role_nav.append(f'<a href="#role-{slug}">{esc(label)}</a>')
        cards.append(f'<article class="contribute-role" id="role-{slug}"><h3>{esc(label)}</h3><p>{esc(tr(zh_text,en_text))}</p><a href="{REPO}/issues/{n}">{tr("查看可参与任务","See a starter task")} ↗</a></article>')
    snap=json.loads((ROOT/"contribution-tasks.json").read_text())
    tasks="".join(f'<li><a href="{REPO}/issues/{r["number"]}">#{r["number"]} · {esc(tr(r["zh"],r["en"]))}</a></li>' for r in snap["open_tasks"])
    return f'''<!doctype html><html lang="{tr("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>
<meta name="description" content="{tr("为中文卒中资源库贡献公开、可核实的信息。","Contribute verifiable public information to the Chinese Stroke Resources project.")}">
{page_metadata(lang,title,tr("为中文卒中资源库贡献公开、可核实的信息。","Contribute verifiable public information to Chinese Stroke Resources."),DOMAIN+own)}{BRAND_STYLE}
<link rel="canonical" href="{DOMAIN}{own}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}/contribute/"><link rel="alternate" hreflang="en" href="{DOMAIN}/en/contribute/"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/contribute/">
<link rel="icon" type="image/png" href="/assets/stroke-technology-icon.png"><meta name="theme-color" content="#0e3134"><link rel="stylesheet" href="/assets/style.css"></head>
<body><a class="skip" href="#main">{tr("跳到内容","Skip to content")}</a><header><div class="shell bar"><a class="brand" href="{root}"><span class="brand-mark"><img src="/assets/stroke-technology-icon.png" width="36" height="36" alt=""></span><span class="brand-name">Stroke Technology<small>{tr("中文卒中资源库","Chinese Stroke Resources")}</small></span></a><nav aria-label="{tr("导航","Navigation")}"><a href="{root}">{tr("返回资源库","Browse resources")}</a><a href="{REPO}">GitHub ↗</a><a href="{other}" lang="{tr("en","zh-CN")}">{tr("English","中文")}</a></nav></div></header>
<div class="emergency"><div class="shell"><strong>{tr("疑似卒中：中国大陆立即拨打 120。","Suspected stroke in mainland China: call 120 immediately.")}</strong> {tr("本页并非求医或紧急求助途径。","This page is not a care or emergency contact route.")}</div></div>
<main id="main" class="shell contribution-main"><h1>{tr("参与共建","Help build Chinese Stroke Resources")}</h1><p>{tr("选择一项小任务，并提供一条可核实的公开来源。","Pick one small task and share one verifiable public source.")}</p>
<aside class="contribute-privacy"><strong>{tr("提交前请阅读","Before you submit")}</strong><p>{warn}</p></aside>
<div class="hero-actions"><a class="primary" href="{esc(issue(tr("推荐公开资源","Suggest a public resource")))}">{tr("提交或纠正来源","Submit or correct a source")} ↗</a><a class="secondary" href="/data/public-resource-template.md" download>{tr("下载空白模板","Download blank template")}</a></div>
<section aria-labelledby="role-heading"><h2 id="role-heading">{tr("选择参与方式","Choose how to contribute")}</h2><nav class="contribute-roles-nav" aria-label="{tr("按角色跳转","Jump to a role")}">{"".join(role_nav)}</nav><div class="contribute-roles-grid">{"".join(cards)}</div></section>
<section aria-labelledby="starter-heading"><h2 id="starter-heading">{tr("可参与的任务","Starter tasks")}</h2><p>{tr("以下为核查时开放的任务，并非实时状态。请查看 GitHub 最新状态。","These issues were open when checked; GitHub is the live source of status.")} <time datetime="{esc(snap["checked"])}">{esc(snap["checked"])}</time>.</p><ul class="contribute-tasks">{tasks}</ul><a href="{REPO}/issues">{tr("查看所有实时任务","See all current GitHub issues")} ↗</a></section>
<section aria-labelledby="copy-heading"><h2 id="copy-heading">{tr("复制内容","Copy the submission template")}</h2><p>{tr("没有 GitHub 帐号时，也可离线准备；此站不会接收或上传任何内容。","You can prepare this offline without a GitHub account. This site does not accept or upload submissions.")}</p><pre class="contribute-template">{esc(TEMPLATE)}</pre><a href="{REPO}/blob/main/GET_INVOLVED.md">{tr("阅读完整参与指南","Read the full participation guide")} ↗</a></section>
</main><footer class="shell"><p>{tr("Stroke Technology 公益项目；非政府机构，亦非临床认可。","A public-good project from Stroke Technology, not a government or clinical service.")}</p><a href="{REPO}/blob/main/CONTRIBUTING.md">{tr("贡献与审阅指南","Contribution and review guide")} ↗</a>{socials_and_products(lang)}</footer></body></html>'''
