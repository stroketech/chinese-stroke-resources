"""Offline bilingual directory lookup. Educational metadata only."""
import argparse
import datetime as dt
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

CATALOG = Path(__file__).resolve().parents[1] / "catalog" / "sources.json"
CATEGORIES = {"awareness", "prevention", "research", "rehab", "hospital",
              "benefits", "training", "tech", "apps", "project", "privacy"}

def validate(records):
    ids, urls = set(), set()
    for row in records:
        key, raw_url = row["id"], row["url"]
        parsed = urlsplit(raw_url)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in ids:
            raise ValueError(f"Invalid or duplicate ID: {key}")
        if parsed.scheme != "https" or not parsed.hostname or raw_url in urls or parsed.username:
            raise ValueError(f"Invalid or duplicate HTTPS source: {key}")
        if row["category"] not in CATEGORIES or row["reuse"] != "link-only":
            raise ValueError(f"Invalid category or reuse mode: {key}")
        dt.date.fromisoformat(row["checked"])
        for field in ("title_zh", "title_en", "jurisdiction", "evidence_type", "scope_note"):
            if not row[field].strip():
                raise ValueError(f"Missing {field}: {key}")
        ids.add(key)
        urls.add(raw_url)
    return records

def normalize(s):
    return unicodedata.normalize("NFKC", s).casefold()

def find(records, query="", category=None):
    words = normalize(query).split()
    out = []
    for row in records:
        if category and row["category"] != category:
            continue
        content = normalize(" ".join(row[k] for k in
                            ("title_zh", "title_en", "jurisdiction", "scope_note", "id")))
        if all(w in content for w in words):
            out.append(row)
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", nargs="?", default="", help="Topic only, never patient details.")
    p.add_argument("--category", choices=sorted(CATEGORIES))
    p.add_argument("--check", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    records = validate(json.loads(CATALOG.read_text(encoding="utf-8")))
    if args.check:
        print(f"{len(records)} structurally valid link-only rows; link reachability was not tested.")
        return
    matches = find(records, args.query, args.category)
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
        return
    for row in matches:
        print(f'{row["title_zh"]} / {row["title_en"]} | {row["jurisdiction"]}')
        print(f'{row["url"]} | {row["evidence_type"]} | {row["checked"]}')
        print(row["scope_note"])
    if not matches:
        print("未找到匹配来源 / No matching sources.")

if __name__ == "__main__":
    main()
