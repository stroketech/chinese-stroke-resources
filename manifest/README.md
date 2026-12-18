# 中文卒中资源清单 / Public resource manifest v1

The navigator should consume one catalog, not scrape the site. This offline generator indexes **metadata and links only**. It does not verify live service capacity, licensing, treatment outcomes, product stock or clinical review. Mainland emergency guidance lives in the project’s emergency guide; a directory result is never dispatch advice.

## Build and verify / 生成与验证

Run from the repo root with Python 3.10+; the builder has no third-party runtime dependency.

```sh
python tools/find_sources.py --check
python tools/build_resource_manifest.py --check
python tools/build_resource_manifest.py --out /tmp/china-stroke-resources-v1
python tools/build_resource_manifest.py --out /tmp/china-stroke-resources-v1 --check
python -m unittest discover -s tests -v
```

Outputs: `resources.v1.json` (routes and records), `resources.v1.csv` (flat public index), and `source-cards.v1.md` (human-readable cards). The JSON contract is [schema.v1.json](schema.v1.json). Output is sorted and deterministic from the checkout; generate it during local review or as an explicit web build step rather than committing duplicate snapshots. There is no hosted CI, deployment, redirect, or automatic publication in this PR.

## Scope / 来源与限制

- Every row in the source catalog retains its existing ID. The legacy lookup is unchanged. Sources can add optional `publication_date`, `province`, `locality`, `publisher`, `languages`, `audiences`, `topics`, and `related_ids` when verified; no missing values are estimated.
- Every structured hospital, rental-device, open-tool and public idea row has its own record. A course row explicitly references the original training source by ID. Aspirational ideas are separate and marked `proposed`, not claims of service gaps. Archived training is not treated as open intake.
- Guide pages are explicitly allowlisted in [inputs.json](inputs.json). The draft first-week checklist is explicitly excluded: its blank clinical handoff template is not promoted as a reviewed navigator result. Other Markdown not on the allowlist remains available at its existing GitHub location but is not exported: navigation, locale mirrors, process notes, source coverage tables, and authoring material are not independent resource records. Named entities inside prose need a structured, verified source record before becoming separate listings.
- `verified_on` is a recorded source-check date, not necessarily a publication date or a current-availability check. `reuse: link-only` applies to exports even when a linked project separately declares a software license. Exact source matches and explicit `source_ids` are bibliography links, not endorsement. Multiple entities can share one source; uniqueness applies to source records, not evidence reused by those entities.
- The browser route contract is `/resources/<id>`. These are intended navigator routes, not claims that a public site is deployed. An old ID can be mapped to an existing ID in `redirects`; chains, dangling aliases and collisions with current IDs are rejected. Keep explicit source/guide IDs and numeric manufacturer catalog identifiers stable. Where upstream has no immutable ID, use the hospital’s province, locality and official Chinese name, or the tool’s upstream brand name. Before changing one of those identity fields, capture the previous derived ID and add its redirect.
- Public records contain no clinical cases, participant identities, account credentials, unpublished material, or claims inferred from technologies. Route, format, link safety, duplicate IDs/source URLs, state and referenced-record checks run offline and do not validate upstream reachability. Export only from an approved release checkout.

## Sample contribution / 示例

1. Add a link-only entry with bilingual titles, evidence scope and verified date to the canonical source catalog.
2. If it is a provider training route rather than a regulation, exam, ranking or recruitment example, add the existing source ID to `training_sources`. The course inherits the date and public source details and links back to the original record.
3. Run the check and tests; review exported JSON and cards for misleading language. Use the repository’s existing contribution templates and do not include any patient details.
