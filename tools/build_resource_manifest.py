"""Build the public China Stroke Resources lookup manifest (stdlib only, offline)."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, urlsplit, urlunsplit

try:
    from .find_sources import CATEGORIES, validate as validate_catalog
except ImportError:
    from find_sources import CATEGORIES, validate as validate_catalog

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"source", "guide", "institution", "training", "device", "project", "idea"}
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
FIELDS = {
    "id", "type", "category", "title_zh", "title_en", "route", "reuse",
    "state", "url", "path", "origin_path", "source_ids", "related_ids",
    "verified_on", "publication_date", "evidence_type", "scope_note",
    "jurisdiction", "province", "locality", "license_note", "publisher",
    "languages", "audiences", "topics",
}
REQUIRED = {"id", "type", "category", "title_zh", "title_en", "route", "reuse", "state", "origin_path"}
SOURCE_BASE = {"id", "category", "title_zh", "title_en", "jurisdiction",
               "evidence_type", "url", "scope_note", "checked", "reuse"}
SOURCE_OPTIONAL = {"publication_date", "province", "locality", "publisher", "languages",
                   "audiences", "topics", "related_ids"}
# Accept site-only keys but project only the publication date into v1.
SOURCE_SITE_ONLY = {"directory", "published"}
NONPUBLIC = {"draft", "internal", "unreviewed-draft"}
STATE = {"indexed", "proposed"}

def read_json(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))

def only(row, allowed):
    if set(row) - allowed:
        raise ValueError(f"Unsupported metadata fields: {sorted(set(row)-allowed)}")

def text(value):
    if not isinstance(value, str) or not value or not value.strip() or any(ord(c) < 32 for c in value):
        raise ValueError(f"Expected single-line nonempty text: {value!r}")
    if len(value) > 1000:
        raise ValueError("Metadata exceeds plain-text limit.")
    return value

def check_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"Date must be YYYY-MM-DD: {value!r}")
    dt.date.fromisoformat(value)

def check_id(value):
    if not isinstance(value, str) or not re.fullmatch(SLUG, value):
        raise ValueError(f"Invalid record ID: {value!r}")

def canonical_url(url):
    text(url)
    u = urlsplit(url)
    h = u.hostname
    if (u.scheme != "https" or not h or "." not in h or u.username or u.password
            or u.port not in (None, 443) or re.search(r"[\s\\<>]", url)
            or h.endswith((".localhost", ".local", ".internal", ".test", ".invalid"))):
        raise ValueError(f"Invalid public HTTPS URL: {url!r}")
    try:
        address = ipaddress.ip_address(h)
    except ValueError:
        address = None
    if address is not None:
        raise ValueError("Use a public hostname, not an IP address.")
    if any(k.casefold() in {"token","password","secret","access_token","apikey","api_key","session"}
           for k, _ in parse_qsl(u.query, keep_blank_values=True)):
        raise ValueError("URLs must not carry authentication material.")
    return urlunsplit(("https", h.casefold(), u.path.rstrip("/") or "/", u.query, u.fragment))

def safe_path(root, path):
    if not isinstance(path, str) or not re.fullmatch(r"[a-zA-Z0-9_./-]+", path):
        raise ValueError(f"Invalid repository path: {path!r}")
    if any(x in {"", ".", ".."} for x in path.split("/")) or not (root / path).is_file():
        raise ValueError(f"Unresolved repository path: {path!r}")
    return path

def make(kind, key, category, zh, en, origin, **kwargs):
    return dict(id=key, type=kind, route=f"/resources/{key}", category=category,
                title_zh=zh, title_en=en, origin_path=origin, reuse="link-only",
                state="proposed" if kind == "idea" else "indexed", **kwargs)

def stable_key(kind, *identity):
    return kind + "-" + hashlib.sha256("\x1f".join(identity).encode()).hexdigest()[:20]

def by_url(url_index, link):
    return [url_index[canonical_url(link)]] if canonical_url(link) in url_index else []

def build(root=ROOT):
    catalog_path = "catalog/sources.json"
    hospital_path = "directory/hospitals/records.json"
    device_path = "hardware/elder-care/products.json"
    project_path = "research/open-tools/records.json"
    idea_path = "ideas/board.json"
    config_path = "manifest/inputs.json"
    cfg = read_json(root, config_path)
    only(cfg, {"guides", "training_sources", "redirects", "excluded_guides"})
    source_rows = validate_catalog(read_json(root, catalog_path))
    url_index, catalog, records = {}, {}, []
    for x in source_rows:
        only(x, SOURCE_BASE | SOURCE_OPTIONAL | SOURCE_SITE_ONLY)
        url = canonical_url(x["url"])
        if url in url_index:
            raise ValueError(f"Duplicate canonical source URL: {x['id']}")
        url_index[url] = x["id"]
        catalog[x["id"]] = x
        options = {k: x[k] for k in SOURCE_OPTIONAL if k in x}
        if x.get("published"):
            options.setdefault("publication_date", x["published"])
        records.append(make("source", x["id"], x["category"], x["title_zh"], x["title_en"], catalog_path,
                            url=x["url"], jurisdiction=x["jurisdiction"], evidence_type=x["evidence_type"],
                            scope_note=x["scope_note"], verified_on=x["checked"], **options))

    hospital_rows = read_json(root, hospital_path)
    for x in hospital_rows:
        if x.get("current_capacity") is not None:
            raise ValueError("Live capacity requires a separate, reviewed data contract.")
        records.append(make("institution", stable_key("institution", x["province"], x["locality"], x["name_zh"]),
                            "hospital", x["name_zh"], x["name_en"], hospital_path,
                            url=x["source_url"], province=x["province"], locality=x["locality"],
                            evidence_type=x["evidence_class"], verified_on=x["verified_on"],
                            source_ids=by_url(url_index,x["source_url"]),
                            scope_note="Dated directory evidence, not a live statement of capacity or emergency routing."))

    device_rows = read_json(root, device_path)
    for x in device_rows:
        if any(x.get(k) is not None for k in ("stock", "clinical_evidence", "regulatory_status")):
            raise ValueError("Device availability, clinical and regulatory claims require a reviewed data contract.")
        records.append(make("device", "device-"+x["catalog_id"], "tech", x["name_zh"], x["name_en"], device_path,
                            url=x["url"], jurisdiction=x["jurisdiction"], evidence_type=x["evidence_type"],
                            verified_on=x["checked"], source_ids=by_url(url_index,x["url"]),
                            scope_note="A catalog listing, not proof of current stock, efficacy or approval."))

    project_rows = read_json(root, project_path)
    for x in project_rows:
        # Project names are upstream proper names; do not invent localized brand names.
        records.append(make("project", stable_key("project",x["name"]), "tech", x["name"], x["name"], project_path,
                            url=x["url"], jurisdiction=x["language_or_region"], license_note=x["license_note"],
                            scope_note=x["scope_note"], verified_on=x["checked"], source_ids=by_url(url_index,x["url"])))

    idea_rows = read_json(root, idea_path)["items"]
    for x in idea_rows:
        if x["status"] in NONPUBLIC or x["status"] != "proposed":
            raise ValueError(f"Only explicitly proposed ideas are publishable: {x['id']}")
        records.append(make("idea", "idea-"+x["id"].lower(), "project", x["title_zh"], x["title_en"], idea_path,
                            path="ideas/README.md", scope_note=x["first_check"]))

    covered, excluded = set(), cfg["excluded_guides"]
    for row in cfg["guides"]:
        only(row, {"id", "path", "category", "title_zh", "title_en"})
        path = safe_path(root,row["path"])
        if path in covered or path in excluded:
            raise ValueError(f"Duplicate or excluded public guide: {path}")
        covered.add(path)
        markdown = (root / path).read_text(encoding="utf-8")
        if re.search(r"(?mi)^\s*(?:status|visibility|review_state)\s*:\s*(?:draft|internal|private)\s*$",markdown):
            raise ValueError(f"Draft guide cannot be publicly indexed: {path}")
        refs = set()
        for link in re.findall(r"\]\((https://[^)\s]+)\)",markdown):
            refs.update(by_url(url_index,link))
        records.append(make("guide", row["id"], row["category"], row["title_zh"], row["title_en"],
                            config_path, path=path, source_ids=sorted(refs),
                            scope_note="Public educational navigation; inclusion is not clinical review."))

    for path, reason in excluded.items():
        safe_path(root,path)
        text(reason)
    for key in cfg["training_sources"]:
        if key not in catalog or catalog[key]["category"] != "training":
            raise ValueError(f"Unresolved or non-training source: {key}")
        x = catalog[key]
        records.append(make("training", "course-"+key, "training", x["title_zh"], x["title_en"], config_path,
                            url=x["url"], verified_on=x["checked"], scope_note=x["scope_note"],
                            jurisdiction=x["jurisdiction"], evidence_type=x["evidence_type"], source_ids=[key]))
    routes = dict(sorted(cfg["redirects"].items()))
    return validate(root, {
        "schema_version": 1,
        "records": sorted(records,key=lambda x:x["id"]),
        "redirects": routes,
        "excluded_guides": dict(sorted(excluded.items())),
    })

def validate(root, manifest):
    only(manifest, {"schema_version","records","redirects","excluded_guides"})
    if manifest["schema_version"] != 1:
        raise ValueError("Unknown schema version.")
    rows = manifest["records"]
    indexes = {}
    source_urls = set()
    for r in rows:
        only(r,FIELDS)
        if not REQUIRED <= r.keys():
            raise ValueError(f"Missing manifest fields: {sorted(REQUIRED-r.keys())}")
        check_id(r["id"])
        if r["id"] in indexes or r["route"] != "/resources/"+r["id"]:
            raise ValueError(f"Duplicate ID or invalid route: {r['id']}")
        indexes[r["id"]] = r
        if (r["type"] not in KINDS or r["category"] not in CATEGORIES or r["reuse"] != "link-only"
                or r["state"] not in STATE or (r["type"]=="idea") != (r["state"]=="proposed")):
            raise ValueError(f"Invalid or unsafe publication state: {r['id']}")
        for k in r.keys()-{"source_ids","related_ids","languages","audiences","topics"}:
            text(r[k])
        for k in ("source_ids","related_ids","languages","audiences","topics"):
            if k in r and (not isinstance(r[k],list) or len(r[k])!=len(set(r[k]))):
                raise ValueError(f"Expected unique list for {k}: {r['id']}")
            for v in r.get(k,[]):
                (check_id if k.endswith("_ids") else text)(v)
        for k in ("verified_on","publication_date"):
            if k in r:
                check_date(r[k])
        for k in ("path","origin_path"):
            if k in r:
                safe_path(root,r[k])
        if "url" in r:
            url = canonical_url(r["url"])
            if r["type"]=="source":
                if url in source_urls:
                    raise ValueError(f"Duplicate source URL: {url}")
                source_urls.add(url)
        if not {"url","path"} & r.keys():
            raise ValueError(f"Missing evidence or guide destination: {r['id']}")
    for r in rows:
        for key in ("source_ids","related_ids"):
            for linked in r.get(key,[]):
                if linked==r["id"] or linked not in indexes or (key=="source_ids" and indexes[linked]["type"]!="source"):
                    raise ValueError(f"Unresolved or incompatible relation: {r['id']} -> {linked}")
    for old,new in manifest["redirects"].items():
        check_id(old)
        check_id(new)
        if old in indexes or new not in indexes:
            raise ValueError(f"Redirect must point from an unused legacy ID to a live ID: {old} -> {new}")
    return manifest

def json_export(manifest):
    return json.dumps(manifest,ensure_ascii=False,indent=2)+"\n"

def csv_export(manifest):
    cols = ["id","type","category","title_zh","title_en","state","route","url","path",
            "jurisdiction","province","locality","verified_on","evidence_type","reuse","source_ids","scope_note"]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer,fieldnames=cols,extrasaction="ignore",lineterminator="\n")
    writer.writeheader()
    for r in manifest["records"]:
        prepared = {k: (";".join(v) if isinstance(v,list) else v) for k,v in r.items()}
        # Preserve machine JSON exactly, but protect CSV users from spreadsheet formulas.
        prepared = {k: ("'"+v if v.startswith(("=","+","-","@")) else v) for k,v in prepared.items()}
        writer.writerow(prepared)
    return buffer.getvalue()

def markdown_export(manifest):
    def esc(value):
        return re.sub(r"([\\*_~\[\]<>#])",r"\\\1",value)
    lines = ["# 中文卒中资源 / China Stroke Resources",
             "", "Public educational references, not an endorsement or evidence of live availability.", ""]
    for r in manifest["records"]:
        label = esc(r["title_zh"]) if r["title_zh"]==r["title_en"] else esc(r["title_zh"]+" / "+r["title_en"])
        target = r["url"] if "url" in r else "https://github.com/stroketech/chinese-stroke-resources/blob/main/"+r["path"]
        lines.extend([f"### [{label}](<{target}>)", "",
                      f'**{r["type"]} · {r["category"]} · {r["state"]}**',
                      esc(r.get("scope_note","")), ""])
    return "\n".join(lines)+"\n"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--out",type=Path,help="Output directory for versioned JSON, CSV, and Markdown.")
    parser.add_argument("--check",action="store_true",help="Validate and optionally check an existing output directory for drift.")
    args=parser.parse_args()
    try:
        m=build(args.root)
        output={"resources.v1.json":json_export(m),"resources.v1.csv":csv_export(m),"source-cards.v1.md":markdown_export(m)}
        if args.out and args.check:
            for name,value in output.items():
                if (args.out/name).read_text(encoding="utf-8")!=value:
                    raise ValueError(f"Stale generated output: {name}")
        elif args.out:
            args.out.mkdir(parents=True,exist_ok=True)
            for name,value in output.items():
                (args.out/name).write_text(value,encoding="utf-8")
        elif not args.check:
            sys.stdout.write(output["resources.v1.json"])
        if args.check or args.out:
            print(f"Manifest v1: {len(m['records'])} valid public metadata records; no link-reachability test.")
    except (OSError,TypeError,KeyError,ValueError) as e:
        parser.exit(1,f"Manifest rejected: {e}\n")

if __name__ == "__main__":
    main()
