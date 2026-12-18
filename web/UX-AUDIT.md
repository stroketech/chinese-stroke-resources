# China Stroke Resources: 100 UX improvements

**Audit:** 2026-12-17 · [Pinned main](https://github.com/stroketech/chinese-stroke-resources/tree/55c1c63be31c4be94b9ed88b21a7b9bb5afd19b7) · 100 recommendations: **26 P0**, **62 P1**, **12 P2**. P0 = prioritize safety, accessibility, or a principal journey; P1 = build next where dependencies allow; P2 = expansion or optional polish. IDs group related changes, not a global implementation ranking.

## Start here

1. **Safety and reachability:** UX-001, UX-002, UX-005, then UX-061–064. Preserve clinical review and mainland scope.
2. **Reach the right resource:** review [PR #69](https://github.com/stroketech/chinese-stroke-resources/pull/69) first; then UX-021–023 (IME, equivalent bilingual searches, and reset), UX-031–032 (city links and honest empty states).
3. **Can I use this service?** UX-041–043 surface evidence date, intake status and issuer without making the visitor inspect raw metadata.
4. **Will it work on my device?** UX-071, UX-077, UX-081 and UX-090. Verify access separately on real mainland networks; do not assume an isolated probe proves an outage.

## What is already there, and where to start testing

- [Main renderer](build.py): bilingual routes, province details/region source counts, the brand header, a scoped emergency notice and search results. At the pinned commit the province disclosure defaults open on the homepage. PR #69 already stages first-task shortcuts, shorter navigation and tap-to-call on the main template; do not duplicate its scope.
- [Source search](search.js) has NFKC plus a starter alias dictionary and listens directly to `input`. [Organization search](organizations.js) has different tokenization and filters; no form reset is implemented in that script. Treat consistency and input composition as specific regression work.
- [Organization renderer](organizations.py) already emits bilingual detail pages, status, original/registry links and CSV/JSON. The opportunity is discoverability and plain explanation, not adding a parallel directory.
- [City evidence ledger](../directory/city-evidence.md) exists separately from the site generator; turn verified city coverage into actual paths from province pages. Never infer stroke coverage from hospital count or general mortality.
- [Lite mode](lite.py), [contribution flow](contribute.py), [responsive styles](style.css), and [deploy notes](DEPLOY.md) already exist. Improve consistency and verify user journeys rather than rebuilding them.
- Repo review and an attempted public URL check, not a device audit: live homepage and English URL were not accessible from this review environment. The list combines code observations, proposed improvements and verification tasks; it does not claim 100 observed live defects, WCAG conformance, or mainland reachability.
- Reference: [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/). Use 1.4.3/1.4.10/1.4.11 for contrast and reflow, 2.1.1/2.4.7/2.4.11 for keyboard and focus, 2.5.8 for minimum target sizing, 3.1.2 for language of parts, and 4.1.3 for status messages. Separate the internal 44 CSS px design default from the WCAG AA minimum.

## Emergency safety and first actions

Reuse: [#3](https://github.com/stroketech/chinese-stroke-resources/issues/3) · [#17](https://github.com/stroketech/chinese-stroke-resources/issues/17) · [#30](https://github.com/stroketech/chinese-stroke-resources/issues/30).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-001 | P0 | Make the 120 link tappable and phone-friendly on all page families | Reuse open PR #69's main-template work; test tel:120 on home, region, directory, lite and guide screens without placing a call. |
| UX-002 | P0 | Keep the emergency instruction before scrolling on 320 px layouts | Verify it precedes promotional content in reading order and remains visible without a sticky overlay. |
| UX-003 | P0 | Put a clearly scoped emergency handoff on search's high-risk phrase route | Reviewed query fixtures such as 突然说不清 and 脸歪 surface 120 and official guidance without suggesting a diagnosis. |
| UX-004 | P0 | Distinguish mainland 120 from help in other jurisdictions | The location clause stays attached to the number in both languages, including at 200% zoom. |
| UX-005 | P0 | Separate emergency care from the elective hospital directory | A person looking for acute help sees that directories are not dispatch, availability or clinical advice. |
| UX-006 | P1 | Add a plain-language ‘When to seek emergency help’ page | Put the immediate action first, cite the official source, and record clinical review before publishing. |
| UX-007 | P1 | Provide a low-data emergency reference that prints cleanly | On a black-and-white single page the number and geographic scope remain legible without scripts. |
| UX-008 | P1 | Design an accessible emergency visual | If clinically reviewed, pair each symbol with persistent text; understanding must not depend on colour or motion. |
| UX-009 | P1 | Put the source-review date beside emergency educational content | Display a real clinical review date, not a site-build or link-check date. |
| UX-010 | P1 | Test emergency information when scripts and styles fail | Block assets and confirm the phone number, scope, official reference, and non-diagnostic wording still read in order. |

## Homepage, structure and navigation

Reuse: [#17](https://github.com/stroketech/chinese-stroke-resources/issues/17) · [#31](https://github.com/stroketech/chinese-stroke-resources/issues/31) · [#41](https://github.com/stroketech/chinese-stroke-resources/issues/41) · [PR #69](https://github.com/stroketech/chinese-stroke-resources/pull/69).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-011 | P0 | Publish task-first navigation instead of leading with catalog depth | Review #69 before any duplicate implementation; a first-time visitor can reach local care, recovery, support or sources directly. |
| UX-012 | P0 | Give every page family a consistent navigation contract | Home, directory, lite, builders and contribution pages have predictable home/region/help routes while retaining their context. |
| UX-013 | P1 | Introduce a stroke-specific entry for people newly discharged | One action opens the first-week guide; draft status and emergency separation remain apparent. |
| UX-014 | P1 | Separate audience paths without forcing a profile choice | Survivors, families, clinicians and contributors can switch paths at any time with no onboarding form. |
| UX-015 | P1 | Add a true breadcrumb on province, city, category and record views | Each parent is a link and the current location is announced, with a short mobile representation. |
| UX-016 | P1 | Replace the homepage's long province wall with deliberate disclosure | Use #69's in-progress layout; every province remains reachable by keyboard and without JavaScript. |
| UX-017 | P1 | Give section-anchor links meaningful focus destinations | Navigate by keyboard and verify heading focus and visible outline rather than a scroll-only jump. |
| UX-018 | P1 | Add a consistent ‘Change location’ action where geography matters | A reader can switch province or return to the mainland index without losing their orientation. |
| UX-019 | P1 | Make external destinations clear before leaving the site | Labels distinguish first-party guide, GitHub discussion, source site and download without relying on an arrow alone. |
| UX-020 | P2 | Add a short ‘What this directory covers’ explainer | Define people, places, public evidence and exclusions in two sentences with a link to the detailed method. |

## Search, filters and discovery

Reuse: [#19](https://github.com/stroketech/chinese-stroke-resources/issues/19) · [#33](https://github.com/stroketech/chinese-stroke-resources/issues/33) · [#60](https://github.com/stroketech/chinese-stroke-resources/issues/60) · [#73](https://github.com/stroketech/chinese-stroke-resources/issues/73).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-021 | P0 | Ignore interim Mandarin IME composition when applying filters | Pinyin-to-Han typing does not announce zero matches or repaint results until composition ends. |
| UX-022 | P0 | Use the same bilingual alias logic in source search and the organization directory | Tests for 失语, 失語, aphasia and shiyu return consistent relevant records on both surfaces. |
| UX-023 | P0 | Give the organization directory an explicit ‘Clear all’ control | Reset query, region, type and service with one action, then focus the first field and show the unfiltered count. |
| UX-024 | P1 | Add guided city, prefecture and county filtering | Only validated stable geography IDs populate selectors; choosing a parent zeroes incompatible children. |
| UX-025 | P1 | Add dedicated condition and impairment filters | Aphasia, dysphagia and stroke subtype map to reviewed fields; unknown remains unknown. |
| UX-026 | P1 | Distinguish organization, program and service filters from organization kind | A hospital-backed peer programme is still a programme, not a second hospital. |
| UX-027 | P1 | Filter by evidence and intake status | Historic, posted, public-information and intake-unverified values remain distinct; avoid labeling unknown as open. |
| UX-028 | P1 | Show removable active-filter chips with the remaining result count | Each chip has a specific accessible clear name; JS-off browsing still works. |
| UX-029 | P1 | Replace the no-match dead end with specific recovery actions | Offer remove last filter, broaden the region, or browse topics without discarding input automatically. |
| UX-030 | P2 | Rank exact names and explicit regional/service matches above loose keyword hits | Publish judged Mandarin/English fixtures, measure top-5 relevancy and mark explicit unknowns correctly. |

## Province, city and county discovery

Reuse: [#36](https://github.com/stroketech/chinese-stroke-resources/issues/36) · [#37](https://github.com/stroketech/chinese-stroke-resources/issues/37) · [#40](https://github.com/stroketech/chinese-stroke-resources/issues/40) · [#41](https://github.com/stroketech/chinese-stroke-resources/issues/41) · [#80](https://github.com/stroketech/chinese-stroke-resources/issues/80).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-031 | P0 | Link merged city evidence from the relevant province pages | Guangdong and Guangxi expose verified city links; no city link points to an ungenerated route. |
| UX-032 | P0 | Replace ambiguous zero badges with explicit listing states | Zero catalog entries displays ‘Not yet listed’ rather than ‘No services’; test in both locales. |
| UX-033 | P1 | Build locale-matched city landing pages from current evidence IDs | Each city route separates acute care, rehab, training, research and dated statistics; unsupported slots stay blank with explanation. |
| UX-034 | P1 | Add county cards as nested children, not separate cities | Verify name collisions across provinces and explicit parent jurisdiction on each county. |
| UX-035 | P1 | Surface adjacent-region choices without implying transfer or travel feasibility | Include a neutral browse link and a reminder that referrals and capacity require confirmation. |
| UX-036 | P1 | Show whether data is citywide, county-specific or about a single provider | An at-a-glance scope badge stays next to metrics, including on mobile. |
| UX-037 | P1 | Provide a countrywide coverage dashboard distinct from a facility directory | Show verified counts, missing fields and dates; explain how multi-province entries are counted. |
| UX-038 | P1 | Create an accessible region table before making a map | All rankings, if any, use stated denominators; table conveys the same information as any verified future geography. |
| UX-039 | P2 | Add a licensed optional map with a synchronized list | The list works without WebGL, hover or colour, and the map omits unapproved boundary data. |
| UX-040 | P2 | Support shareable region and facet selections without encoding free text | A copied URL restores allowed non-sensitive filters; raw search terms never appear in the URL. |

## Evidence, result cards and detail pages

Reuse: [#25](https://github.com/stroketech/chinese-stroke-resources/issues/25) · [#31](https://github.com/stroketech/chinese-stroke-resources/issues/31) · [#58](https://github.com/stroketech/chinese-stroke-resources/issues/58) · [#73](https://github.com/stroketech/chinese-stroke-resources/issues/73).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-041 | P0 | Distinguish link checked, source published, and content clinically reviewed | A source with only a link-check date cannot display a recent-review badge. |
| UX-042 | P0 | Put status and an honest next action near the top of program details | Historic entries never get an ‘Apply’ button; an uncertain route tells the reader what to confirm. |
| UX-043 | P0 | Show the issuer and evidence type before the external source link | Users can tell an official registry from a provider self-description or a study without opening it. |
| UX-044 | P1 | Give record cards one line of actionable scope | Include who/where and what is documented, not a truncated raw source name alone. |
| UX-045 | P1 | Make the full card's ‘Read details’ text distinct from ‘Open original source’ | Both actions have explicit keyboard focus and accessible names including or associated with the record. |
| UX-046 | P1 | Use localized names and language tags for long bilingual titles | Screen readers switch languages when reading the alternate title and long names wrap. |
| UX-047 | P1 | Make costs and application eligibility legible only when documented | Show free, subsidized, paid or unknown alongside the applicable year and stated applicant scope. |
| UX-048 | P1 | Show verified parent/child organisation relationships as navigable links | Both directions work; external operator names never link to a guessed entity. |
| UX-049 | P1 | Provide a short evidence trail for verified legal status | Registry link, issuing body and checked date show together; no inference from a foundation name. |
| UX-050 | P2 | Preserve removed or renamed records with a clear moved/stale state | Old links still explain what changed and link to a replacement when verified. |

## Survivor, caregiver, and financial access journeys

Reuse: [#1](https://github.com/stroketech/chinese-stroke-resources/issues/1) · [#14](https://github.com/stroketech/chinese-stroke-resources/issues/14) · [#56](https://github.com/stroketech/chinese-stroke-resources/issues/56) · [#70](https://github.com/stroketech/chinese-stroke-resources/issues/70) · [#72](https://github.com/stroketech/chinese-stroke-resources/issues/72) · [#74](https://github.com/stroketech/chinese-stroke-resources/issues/74) · [#75](https://github.com/stroketech/chinese-stroke-resources/issues/75) · [#79](https://github.com/stroketech/chinese-stroke-resources/issues/79).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-051 | P0 | Add a first-week-home checklist labeled educational and print-ready | Use approved bilingual copy and visibly separate the urgent route; never capture patient details. |
| UX-052 | P0 | Add a ‘Do I need a referral?’ section to service records | Separate provider assessment, referral paperwork, and insurer review; display unknown rather than conjecture. |
| UX-053 | P1 | Offer a condition-first path for speech, swallowing, mobility, vision and cognition | Cards lead to scoped resources and don't prescribe an exercise or clearance. |
| UX-054 | P1 | Create a caregiver-start page with three clearly labeled actions | Find home help, prepare for discharge and find peer support all resolve to real pages. |
| UX-055 | P1 | Make the default financial-navigator journey local and conditional | Choose region and support type, see official criteria and what remains unknown; never assert entitlement. |
| UX-056 | P1 | Add a filter for publicly documented language/disability accommodation | Unknown stays visible; do not infer interpretation, wheelchair access or aphasia support from clinic type. |
| UX-057 | P1 | Separate survivor-led peer groups from clinician-led education and historical events | Only a currently documented public route can use ‘How to join’; no private invites. |
| UX-058 | P1 | Add an under-65 / working-age / pediatric path only when named scope exists | Record age eligibility as stated and explain which listings do not apply. |
| UX-059 | P1 | Expose inpatient, outpatient, home and community rehab as different service settings | The link and page title preserve the setting, especially for home-bed and hospital listings. |
| UX-060 | P2 | Add a no-login, client-only ‘Questions to ask’ export | Printable generic checklist with no name, diagnosis, typed notes or server submission. |

## Accessibility and inclusive interaction

Reuse: [#30](https://github.com/stroketech/chinese-stroke-resources/issues/30) · [#32](https://github.com/stroketech/chinese-stroke-resources/issues/32) · WCAG 2.2.

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-061 | P0 | Audit and enlarge primary touch targets | Meet an internal 44 CSS px default for care/emergency actions and confirm WCAG 2.2 target-size requirements elsewhere. |
| UX-062 | P0 | Verify reflow at 320 CSS px and 400% desktop zoom | No horizontal page scrolling for normal content; tables have a labeled accessible overflow region when needed. |
| UX-063 | P0 | Audit text, controls, borders and focus contrast across all templates | Test normal text against WCAG contrast criteria and keep a visible boundary for focused controls. |
| UX-064 | P0 | Check full keyboard order with sticky regions and disclosure widgets | Focus is visible and not obscured; no trap and skip links work on every page family. |
| UX-065 | P0 | Make filter announcements useful rather than noisy | One polite announcement after a committed change; no duplicate events or announcement on every intermediate keystroke. |
| UX-066 | P1 | Test real screen-reader browse journeys | TalkBack/VoiceOver/NVDA verify headings, language changes, filters, disclosure states and card names; record device and result. |
| UX-067 | P1 | Support OS forced-colours mode and Windows high contrast | Links, selected chips and focus remain discernible without website background colours. |
| UX-068 | P1 | Respect reduced motion on any new onboarding, illustration or transition | Turn off nonessential animation with prefers-reduced-motion; never animate an emergency message. |
| UX-069 | P1 | Add user-controlled comfortable text spacing without changing semantics | A user can enlarge line spacing and text without losing controls, titles or source dates. |
| UX-070 | P2 | Create a nonmedical accessibility feedback route with privacy warnings | Users can report route, device and issue without exposing medical or identity data. |

## Chinese localization, readable content and low bandwidth

Reuse: [#32](https://github.com/stroketech/chinese-stroke-resources/issues/32) · [#38](https://github.com/stroketech/chinese-stroke-resources/issues/38) · [#39](https://github.com/stroketech/chinese-stroke-resources/issues/39) · [#54](https://github.com/stroketech/chinese-stroke-resources/issues/54).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-071 | P0 | Audit English/Chinese language-switch parity for deep routes | Each province, directory record and lite page switches to the equivalent route, not the other-language homepage. |
| UX-072 | P1 | Set readable CJK typography with local system-font fallbacks | Native readers test at small and large sizes; test mainland Android/Windows fallbacks and avoid remote fonts. |
| UX-073 | P1 | Use native heading and punctuation conventions in both locales | Chinese has no awkward alphabetic tracking; avoid splitting punctuation or IDs in multiline headings. |
| UX-074 | P1 | Separate reviewed Traditional Chinese UI from alias matching | Do not label search support as a translated interface; release actual language content after native review. |
| UX-075 | P1 | Show a plain-language definition beside clinical abbreviations | First occurrence of terms such as 失语 and OT links to a reviewed explanation without cluttering cards. |
| UX-076 | P1 | Provide equivalent human-reviewed safety and eligibility text | Bilingual field-level checks catch cases where one language loses caveats. |
| UX-077 | P1 | Make lite mode available from every visitor-facing template | No-JavaScript links stay useful even when the full site cannot be fetched; disclose unavailable features. |
| UX-078 | P1 | Add direct links to province and key help sections in lite mode | Avoid forcing a full heavy homepage load when a low-bandwidth user changes region. |
| UX-079 | P2 | Publish a glossary change log and translation-review workflow | Each term has both labels, source and update date without invented provenance. |
| UX-080 | P2 | Prototype regional-language packs as optional companion content | Local reviewers validate terminology and availability; language never silently changes emergency jurisdiction. |

## Performance, reliability and privacy

Reuse: [#20](https://github.com/stroketech/chinese-stroke-resources/issues/20) · [#24](https://github.com/stroketech/chinese-stroke-resources/issues/24) · [#30](https://github.com/stroketech/chinese-stroke-resources/issues/30) · [#31](https://github.com/stroketech/chinese-stroke-resources/issues/31).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-081 | P0 | Establish delivery checks for both locales from representative mainland networks | Record timestamp, region, status and assets; external browser access errors from one location are not proof of a general outage. |
| UX-082 | P0 | Verify production commit and preview indexing separation | Build/version info matches the deployed SHA; preview keeps crawl restrictions and production remains explicitly opted in only. |
| UX-083 | P1 | Set local payload and interaction budgets with measured baselines | Capture HTML/CSS/JS size and input response on a low-end device before setting thresholds. |
| UX-084 | P1 | Split long category/result pages into static navigable chunks | Preserve predictable links and no-JavaScript access instead of hiding the only content behind infinite scroll. |
| UX-085 | P1 | Keep private free-text search local and transient | A network trace shows no query requests, storage or telemetry, including after sharing a filter URL. |
| UX-086 | P1 | Add clear responses for 404, renamed record and service interruption | Bilingual fallback offers home, browse region and reviewed emergency information. |
| UX-087 | P1 | Add local-build link and route parity checks | Catch broken internal paths, duplicate anchors, missing assets and stale legal references without hosted CI. |
| UX-088 | P1 | Prefer self-hosted compressed brand imagery and lazy-load noncritical images | No third-party library or font request blocks the first useful interaction. |
| UX-089 | P1 | Offer a small dated offline reference bundle rather than caching unknown live status | Print/save version has explicit last review, expires appropriately and contains no stored user data. |
| UX-090 | P2 | Test progressive enhancement under slow or interrupted asset loading | Core actions remain available if the search script fails; avoid claiming offline support without a real test. |

## Contribution, review and measurement

Reuse: [#23](https://github.com/stroketech/chinese-stroke-resources/issues/23) · [#24](https://github.com/stroketech/chinese-stroke-resources/issues/24) · [#25](https://github.com/stroketech/chinese-stroke-resources/issues/25) · [#34](https://github.com/stroketech/chinese-stroke-resources/issues/34) · [#71](https://github.com/stroketech/chinese-stroke-resources/issues/71) · [#77](https://github.com/stroketech/chinese-stroke-resources/issues/77).

| ID | Priority | Improvement | Acceptance check |
| --- | --- | --- | --- |
| UX-091 | P0 | Put a source-specific correction action on every detail page | Prefill only the public record ID and source URL; explicitly prohibit filling in patient details. |
| UX-092 | P1 | Explain correction vs new submission vs clinical review | Different public templates use predictable fields and don't require a single catch-all workflow. |
| UX-093 | P1 | Show a public source's review lifecycle without promising edits | Distinguish suggested, evidence checked, ready for native/clinical review, and published. |
| UX-094 | P1 | Add copyable citation and source-priority notes | One action copies title, issuer, URL, and known dates; no false attribution when dates are missing. |
| UX-095 | P1 | Expose a public change log and source-specific last substantive edit | A citation refresh does not silently change program status or eligibility. |
| UX-096 | P1 | Make CSV/JSON downloads comprehensible to nontechnical users | Provide field glossary, size, row definition, generation date and a note on unknowns and geography. |
| UX-097 | P1 | Build issue handoffs from the existing backlog, not 100 duplicate tickets | Link all recommendations to parent issues, sequence them and break out only genuinely new independently testable work. |
| UX-098 | P1 | Run scripted task-based usability reviews with nonpatient scenarios | Test find local rehab, interpret historical status, share emergency guidance, and report a wrong source in both locales. |
| UX-099 | P2 | Provide an opt-in accessibility testing brief for volunteers | Use redacted examples and informed participation; do not collect survivor health data. |
| UX-100 | P2 | Track usefulness without personal search collection | Prefer aggregate availability, link failure and voluntary usability feedback; no health-status profiling or remote query logging. |

## Definition of done

- Link code changes to these IDs and existing parent issues. Fix a few related behaviours per PR; do not open 100 new issues.
- Verify both locales, keyboard navigation, JS-off paths, slow connections and representative narrow screens on a local or authorized preview. For user-facing status claims, require an actual authoritative source and record its date; do not infer intake, capacity, eligibility or medical advice.
- Preserve privacy, evidence and preview indexing rules. No production changes, new data capture, hosted CI or DNS work from this audit.
