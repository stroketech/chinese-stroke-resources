"""Build an optional image-free, script-optional navigator for slow connections."""
from site_brand import page_metadata, socials_and_products
import benefit_dates
from html import escape
from pathlib import Path
from urllib.parse import quote

DOMAIN = "https://china.stroke.tools"
ROOT_BUDGET = 8_000
CATEGORY_BUDGET = 45_000
PAGE_SIZE = 18

STYLE = """<style>
:root{color-scheme:light;font:1.0625rem/1.65 system-ui,-apple-system,"Noto Sans CJK SC","PingFang SC",sans-serif;color:#183633;background:#f3faf7}
body{margin:0;padding:clamp(12px,4vw,32px);overflow-wrap:anywhere}main,header,footer{max-width:45rem;margin:auto}
h1,h2{line-height:1.25;margin:.55em 0}p{margin:.55em 0}header{border-bottom:1px solid #b7d5ca;padding-bottom:.55rem}
nav ul{display:flex;flex-wrap:wrap;column-gap:1rem;list-style:none;padding:0;margin:0}li{margin:.2em 0}
a{color:#12665c;text-underline-offset:.15em}nav a,.index a{display:inline-flex;align-items:center;min-height:44px}
a:focus-visible{outline:3px solid #905600;outline-offset:3px}.urgent{background:#fff0ec;color:#74271b;padding:.5rem .7rem;border-left:4px solid #a13d2a}
.index,.refs{padding-left:1.35em}.refs li{padding:.55em 0;border-bottom:1px solid #c7ded5}.refs small{display:block;color:#405e58}.refs a{font-weight:650}
.jump{display:inline-flex;min-height:44px;align-items:center}footer{margin-top:1.25em;border-top:1px solid #b7d5ca}
@media print{body{background:white;color:black}nav,.jump{display:none}a{color:#000;text-decoration:underline}.refs li{break-inside:avoid}}
</style>"""

def make_lite(out: Path, rows: list[dict], cats: dict):
    en_route = "/en/"
    for lang, root in (("zh", "/"), ("en", en_route)):
        zh = lang == "zh"
        tr = lambda cn,en: cn if zh else en
        label = "title_zh" if zh else "title_en"
        city_label = tr("浏览省市", "Browse provinces")
        other = "/en/" if zh else "/"
        route_label = tr("省流模式", "Low-data mode")
        def shell(title, body, category="", page_num=1):
            suffix = f"lite/{category}/" if category else "lite/"
            if page_num > 1:
                suffix += f"page/{page_num}/"
            canonical = DOMAIN+root+(f"categories/{category}/" if category else "")
            return f'''<!doctype html><html lang="{tr("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · {route_label}</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="{canonical}"><meta name="description" content="{escape(description,quote=True)}">{page_metadata(lang,title,description,canonical,collection=True)}{STYLE}{benefit_dates.SCRIPT if "data-cutoff=" in body else ""}</head>
<body><header><a class="jump" href="#main">{tr("跳到内容","Skip to content")}</a><nav aria-label="{tr("导航","Navigation")}"><ul><li><a href="{root}">{tr("返回完整资源库","Full directory")}</a></li><li><a href="{other+suffix}" lang="{tr("en","zh-CN")}">{tr("English","中文")}</a></li><li><a href="{root}contribute/">{tr("参与共建","Contribute")}</a></li></ul></nav></header>
<main id="main"><p class="urgent"><strong>{tr("疑似卒中：中国大陆立即拨打 120。即使症状缓解，也要立即求助。","Suspected stroke in mainland China: call 120 immediately, even if symptoms improve.")}</strong></p>
<h1>{escape(title)}</h1>{body}</main><footer><p>Stroke Technology · {tr("公益资料；不提供急救转诊或个体诊疗。","Public information; not emergency routing or individual care.")}</p>{socials_and_products(lang,lite=True)}</footer></body></html>'''
        counts = {k:sum(r["category"]==k for r in rows) for k in cats}
        names = {k:v[0 if zh else 1] for k,v in cats.items()}
        index = ''.join(f'<li><a href="{root}lite/{k}/">{escape(names[k])} · {counts[k]}</a></li>' for k in cats if counts[k])
        description = tr("轻量页面不加载图片、可执行脚本或外部字体。按主题打开公开来源；完整搜索与省市目录在标准版。","This view loads no images, executable scripts or external fonts. Browse public sources by topic; use the full directory for search and province coverage.")
        html = shell(tr("中文卒中资源库 · 省流模式","Chinese Stroke Resources · Low-data mode"),
                     f'<p>{description}</p><a class="jump" href="{root}#provinces">{city_label} ↗</a> <a class="jump" href="{root}next-steps/">{tr("出院后下一步","After discharge: next steps")}</a><ul class="index">{index}</ul>')
        path = out/root.strip("/")/"lite"
        path.mkdir(parents=True,exist_ok=True)
        if len(html.encode())>ROOT_BUDGET:
            raise ValueError("Low-data home exceeded byte budget")
        (path/"index.html").write_text(html,encoding="utf-8")
        for k in cats:
            if not counts[k]:
                continue
            lis=[]
            for r in rows:
                if r["category"]!=k:
                    continue
                href=escape(r["url"],quote=True)
                meta=escape(r["jurisdiction"]+" · "+r["checked"])
                if k == "benefits" or r["id"] in benefit_dates.END:
                    meta += " · " + benefit_dates.live_notice(r["id"], lang)
                    if r["id"] in benefit_dates.END:
                        meta += " · " + escape(r["scope_note"])
                full=escape(f"{root}categories/{k}/#{quote(r['id'],safe='')}",quote=True)
                lis.append(f'<li><a href="{href}">{escape(r[label])} ↗</a><small>{meta} · <a href="{full}">{tr("来源说明","Source notes")}</a></small></li>')
            chunks = [lis[i:i+PAGE_SIZE] for i in range(0,len(lis),PAGE_SIZE)]
            def page_link(n):
                return root + f"lite/{k}/" + (f"page/{n}/" if n>1 else "")
            for i,chunk in enumerate(chunks,1):
                nav = []
                if i>1:
                    nav.append(f'<a class="jump" rel="prev" href="{page_link(i-1)}">{tr("上一页","Previous page")}</a>')
                if i<len(chunks):
                    nav.append(f'<a class="jump" rel="next" href="{page_link(i+1)}">{tr("下一页","Next page")}</a>')
                pages=f'<p>{tr("页","Page")} {i} / {len(chunks)}</p>' if len(chunks)>1 else ""
                body=f'<a class="jump" href="{root}lite/">{tr("返回轻量主题列表","Back to low-data topics")}</a><p>{tr("收录不代表临床认可。","Listing is not clinical endorsement.")}</p>{pages}<ol class="refs" start="{(i-1)*PAGE_SIZE+1}">{"".join(chunk)}</ol><div>{" · ".join(nav)}</div>'
                h=shell(names[k],body,k,i)
                if len(h.encode())>CATEGORY_BUDGET:
                    raise ValueError(f"Low-data category {k} page {i} exceeded byte budget")
                target=path/k if i==1 else path/k/"page"/str(i)
                target.mkdir(parents=True,exist_ok=True)
                (target/"index.html").write_text(h,encoding="utf-8")
