# 公益目录数据说明 / Directory data and verification

The directory derives from optional `directory` metadata on individual rows of [the source catalog](../catalog/sources.json). There is one maintained catalog, not a separate duplicate database. A stable source row ID is the directory item ID. A separate clinical research article or a second citation for the same entity does not automatically earn another item. Organization, program and service counts are reported separately. All rows are link-only.

| 字段 / Field | 使用方式 / Use |
| --- | --- |
| `kind`, `record_type` | Publicly documented operator type (foundation, association, government, hospital, research, community, network) and organization vs program vs service. A foundation-sponsored program is not another charity. Source evidence, not a legal certification. |
| `status` | `public-information` means a published route to check, not confirmed live intake; `posted-call` is a published call subject to its own scope and window; `historical` is evidence of past activity; `unverified-intake` means no verified current pathway. |
| `provinces` | Explicitly evidenced geography; national and unspecified scopes are not expanded to all 31. Coverage means at least one geographically assigned record, not demonstrated service access in all districts. |
| `services`, `conditions`, `disabilities`, `source_scope` | Filter tags are explicit. Stroke-specific, stroke-inclusive and general disability/support are separate. Absence of a tag means no positive evidence in that record, not that the provider cannot help. |
| `aliases`, `pinyin` | Add verified historical names, exact abbreviations and reviewed pinyin. Empty pinyin is unknown/missing rather than guessed transliteration. |
| `parent_id`, `parent_name` | Link a supported parent/host when known. Evidence of collaboration does not establish a legal subsidiary. |
| `legal` | Null means unverified, not no. Record verified registered name, code, authority, charity recognition, public fundraising and foreign participation only when supported by an official record and date. A founding charter or donor report alone is not registry confirmation. |
| `unresolved`, row `checked` | Date and questions to check next; do not show organization legal status or unconfirmed service as verified. |

## Province, language and safety review

Only add official public organizational channels. Do not publish personal phones, fund-transfer details, patient contacts, subscriber or benefit records. Use the [charity-law reading guide](nonprofit-and-collaboration-law.md) before labeling fundraising or NGO routes. Recheck dated calls and local service before telling anyone it is active. Check simplified Chinese, English, keyboard/zoom, print and a low-bandwidth phone. Keep a searchable text alternative if official cartographic boundaries or use rights have not been verified.

Common gaps: verified operating status for smaller charities; pinyin for less-documented entries; direct directories for hospital social-work offices; public survivor-led peer groups; post-discharge care in rural counties; and an approved geographic dataset. Do not create inferred registry IDs or generate pages naming individuals.
