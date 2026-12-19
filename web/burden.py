"""Static, bilingual, source-linked visualizations for aggregate China stroke data."""
from html import escape
from pathlib import Path
import json
import math

ROOT=Path(__file__).resolve().parents[1]
DOMAIN="https://china.stroke.tools"
GITHUB="https://github.com/stroketech/chinese-stroke-resources"
DATA=ROOT/"research"/"stroke-burden"/"data.json"

def read_data():
    d=json.loads(DATA.read_text(encoding="utf-8"))
    if d["schema_version"]!=1:
        raise ValueError("Unsupported stroke burden schema")
    def interval(point,ui):
        if len(ui)!=2 or not all(math.isfinite(x) for x in (point,*ui)) or not ui[0]<=point<=ui[1]:
            raise ValueError("Invalid estimate / uncertainty interval")
    for r in d["national"]:
        interval(r["china"],r["ui"])
        if r["year"]!=2023 or r["source"] not in d["sources"] or ("world_rounded" in r and not 0<r["china"]<=r["world_rounded"]):
            raise ValueError("Invalid national measure")
    for r in d["trends"]:
        interval(r["change"],r["ui"])
        if r["ui"][0]<-100 or r["ui"][1]>20:
            raise ValueError("Update the common plot axis before adding this trend")
    for r in d["subtypes"]:
        interval(r["incident_millions"],r["incident_ui"]);interval(r["death_millions"],r["death_ui"])
    for r in d["surveillance"]["rows"]:
        if any(not 0<=r[k]<=220 for k in ("all","male","female")):
            raise ValueError("Update the common crude mortality axis")
    interval(d["rehabilitation"]["estimate_millions"],d["rehabilitation"]["ui"])
    return d

def build(out):
    d=read_data()
    for lang in ("zh","en"):
        root="/" if lang=="zh" else "/en/"
        page=out/root.strip("/")/"data"
        page.mkdir(parents=True,exist_ok=True)
        (page/"index.html").write_text(render(d,lang),encoding="utf-8")
    (out/"data"/"china-stroke-burden.json").write_bytes(DATA.read_bytes())

def render(d,lang):
    zh=lang=="zh"
    tr=lambda cn,en: cn if zh else en
    e=lambda s:escape(str(s),quote=True)
    root=tr("/","/en/")
    other=tr("/en/data/","/data/")
    own=root+"data/"
    title=tr("中国卒中数据","Stroke in China: data explorer")
    def la(r):return e(r["zh" if zh else "en"])
    def million(n):
        return f"{n/10000:,.1f} 万" if zh else f"{n/1000000:.2f} million"
    def source(key,label):
        s=d["sources"][key]
        return f'<a href="{e(s["url"])}">{e(label)} ↗</a>'
    def estimate(p,ui,fmt):
        return f'{fmt(p)} <span class="data-ci">({fmt(ui[0])}–{fmt(ui[1])})</span>'
    def signed(v):return f'{v:+.1f}%'.replace('-','−')
    cards=''.join(f'<article><h3>{la(r)}</h3><strong>{million(r["china"])}</strong><small>{tr("95% 不确定区间","95% uncertainty interval")}: {million(r["ui"][0])}–{million(r["ui"][1])}</small></article>' for r in d["national"])
    shares=[]
    for r in d["national"]:
        if "world_rounded" not in r:
            continue
        p=round(100*r["china"]/r["world_rounded"])
        shares.append(f'<div class="data-bar-row"><span>{la(r)}</span><meter min="0" max="100" value="{p}" aria-hidden="true"></meter><strong>≈{p}%</strong></div>')
    def pos(v):return 100*(v+100)/120
    trends=[]
    for r in d["trends"]:
        lo,hi=r["ui"];h=pos(hi);l=pos(lo)
        uncertain=tr("方向不确定（区间跨零）","Direction uncertain (interval crosses zero)") if lo<=0<=hi else ""
        trends.append(f'<div class="data-trend"><div><strong>{la(r)}</strong><small>{signed(r["change"])} · 95% UI {signed(lo)} {tr("至","to")} {signed(hi)} {e(uncertain)}</small></div><div class="data-track" aria-hidden="true" style="--zero:{pos(0):.3f}%;--low:{l:.3f}%;--span:{h-l:.3f}%;--dot:{pos(r["change"]):.3f}%"><span class="data-error"></span><span class="data-point"></span></div></div>')
    demo=''
    for key,region in (("all",tr("总体","All residents")),("male",tr("男性","Male residents")),("female",tr("女性","Female residents"))):
        bars=''.join(f'<div class="data-bar-row"><span>{la(r)}</span><meter min="0" max="220" value="{r[key]:.2f}" aria-hidden="true"></meter><strong>{r[key]:.2f}</strong></div>' for r in d["surveillance"]["rows"])
        demo+=f'<details class="data-demographic" {"open" if key=="all" else ""}><summary>{region}</summary>{bars}</details>'
    subtype=''
    for r in d["subtypes"]:
        subtype+=f'<article><h3>{la(r)}</h3><p>{tr("新发","New strokes")}: {estimate(r["incident_millions"],r["incident_ui"],lambda v:million(v*1000000))}</p><p>{tr("死亡","Stroke deaths")}: {estimate(r["death_millions"],r["death_ui"],lambda v:million(v*1000000))}</p></article>'
    sources=''.join(f'<li>{source(key,s["title"])} <small>{e(s["locator"])}</small></li>' for key,s in d["sources"].items())
    need=d["rehabilitation"]
    return f'''<!doctype html><html lang="{tr("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | Stroke Technology</title>
<meta name="description" content="{tr("有来源和不确定区间的中国卒中估计、城乡监测和长期趋势。","Sourced China stroke burden, mortality surveillance and long-term trends with uncertainty intervals.")}">
<link rel="canonical" href="{DOMAIN}{own}"><link rel="alternate" hreflang="zh-CN" href="{DOMAIN}/data/"><link rel="alternate" hreflang="en" href="{DOMAIN}/en/data/"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/data/">
<meta name="theme-color" content="#0e3134"><link rel="icon" href="/assets/stroke-technology-icon.png"><link rel="stylesheet" href="/assets/style.css"></head>
<body><a class="skip" href="#main">{tr("跳到正文","Skip to content")}</a><header><div class="shell bar"><a class="brand" href="{root}"><span class="brand-mark"><img src="/assets/stroke-technology-icon.png" width="36" height="36" alt=""></span><span class="brand-name">Stroke Technology<small>{tr("中文卒中资源库","Chinese Stroke Resources")}</small></span></a>
<nav aria-label="{tr("导航","Navigation")}"><a href="{root}">{tr("资源库","Resource library")}</a><a href="{root}contribute/">{tr("参与共建","Contribute")}</a><a lang="{tr("en","zh-CN")}" href="{other}">{tr("English","中文")}</a></nav></div></header>
<div class="emergency"><div class="shell"><strong>{tr("疑似卒中：中国大陆立即拨打 120。即使症状缓解也应求助。","Suspected stroke in mainland China: call 120 immediately, even if symptoms improve.")}</strong></div></div>
<main id="main" class="shell burden-main">
<div class="data-hero"><p>STROKE TECHNOLOGY · {tr("公共数据与研究","Public data & research")}</p><h1>{e(title)}</h1><p>{tr("查阅中国卒中的模型估计、死亡监测和康复需求。不同年份、分母与口径不可混用。","Explore modeled stroke burden, mortality surveillance and rehabilitation need. Years, denominators and methods are kept separate.")}</p>
<div class="hero-actions"><a class="primary" href="#national">{tr("查看核心数据","See core numbers")}</a><a class="secondary" href="/data/china-stroke-burden.json">{tr("查看数据 JSON","View aggregate JSON")}</a></div></div>
<nav class="data-section-nav" aria-label="{tr("本页目录","On this page")}"><a href="#national">{tr("全国数据","National")}</a><a href="#trends">{tr("长期趋势","Trends")}</a><a href="#surveillance">{tr("城乡监测","Urban/rural")}</a><a href="#subtypes">{tr("卒中分型","Subtypes")}</a><a href="#evidence">{tr("证据与贡献","Sources")}</a></nav>
<section id="national" class="data-panel"><h2>{tr("2023 年全国疾病负担估计","2023 national burden estimates")}</h2><p>{tr("全球疾病负担研究（GBD 2023）的模型估计，不是实时统计或同一批患者。DALY 表示失去的健康寿命年数，不是人数。","GBD 2023 modeled estimates, not live counts or one patient cohort. DALYs count healthy years lost, not people.")}</p><div class="data-cards">{cards}</div>
<h3>{tr("占全球同类指标的大致比例","Approximate share of the same global measure")}</h3><div class="data-bars">{"".join(shares)}</div><p>{tr("使用同一 GBD 年份全国估计除以已四舍五入的全球估计。","China's estimate divided by the corresponding rounded global estimate for the same GBD year.")} {source("china_counts","JACC: Asia, Table 1")} · {source("world_counts","Global Fact Sheet, Table 1")}</p></section>
<section id="trends" class="data-panel"><h2>{tr("死亡率下降，康复仍需支持","Mortality declined; disability remains a concern")}</h2><p>{tr("1990–2023 年年龄标准化率的相对变化。点为估计，线为 95% 不确定区间。区间跨零意味着方向不确定。","Relative changes in age-standardized rates from 1990 to 2023. Dots are estimates; lines are 95% uncertainty intervals. An interval crossing zero leaves the direction uncertain.")}</p>
<div class="data-axis"><span>−100%</span><span style="left:41.667%">−50%</span><span style="left:83.333%">0%</span><span>+20%</span></div>{"".join(trends)}
<p>{tr("YLL 指过早死亡损失的寿命年，YLD 指伤残生存年。它们不是个体预后。","YLL means years of life lost to premature death; YLD means years lived with disability. Neither describes individual prognosis.")} {source("china_statistics","China Stroke Statistics 2023, Tables 1–4")}</p></section>
<section id="surveillance" class="data-panel"><h2>{tr("2021 年城市与农村死亡监测","2021 urban and rural mortality surveillance")}</h2><p>{tr("全国死亡监测系统：每 10 万人粗死亡率。不同于 2023 年 GBD 年龄标准化率，不能据此推断城乡差异成因。","National Mortality Surveillance System: crude deaths per 100,000 residents. Do not compare directly to 2023 GBD age-standardized rates or infer why the regional difference exists.")}</p>
{demo}<p>{source("china_statistics","China Stroke Statistics 2023, Figure 1")}</p></section>
<section id="subtypes" class="data-panel"><h2>{tr("卒中分型与康复需求","Stroke subtypes and rehabilitation need")}</h2><p>{tr("2023 年分型人数估计及 95% 不确定区间。死亡人数不是同一批新发病例的结局。","Estimated 2023 subtype counts and 95% uncertainty intervals. Deaths are not outcomes from the same cohort of new cases.")}</p><div class="data-cards data-subtypes">{subtype}</div>
<div class="data-need"><h3>{tr("2019 年估计可能受益于卒中康复","Estimated potential need for stroke rehabilitation in 2019")}</h3><p>{estimate(need["estimate_millions"],need["ui"],lambda v:million(v*1000000))}</p><p>{tr("来自另一项针对 2019 年的模型研究，不是接受治疗的人数。","A separate 2019 modeling study, not a count of people who received care.")} {source("rehabilitation","Rehabilitation needs study")}</p></div>
<p>{source("china_statistics","China Stroke Statistics 2023, results")}</p></section>
<section id="evidence" class="data-panel"><h2>{tr("来源、范围与贡献","Sources, scope and contribution")}</h2>
<ul class="data-sources">{sources}</ul><p>{tr("省级来源目录不代表省级卒中负担。只有具有可比口径、分母和覆盖范围的数据才适合制作地图。未核实的数据不是零。","The province directory is not a province burden map. Comparable definitions, denominators and coverage are required before mapping outcomes; missing data is not zero.")}</p>
<p><a href="{root}#provinces">{tr("查看省市目录","Open province resource directory")}</a> · <a href="{GITHUB}/tree/main/research/stroke-burden">{tr("在 GitHub 核查数据","Audit the dataset on GitHub")}</a> · <a href="{root}contribute/">{tr("建议补充或纠错","Suggest a source or correction")}</a></p>
</section></main><footer class="shell"><p>{tr("Stroke Technology 公益资料；非诊断或临床建议。","Public information from Stroke Technology; not diagnosis or clinical advice.")}</p></footer></body></html>'''
