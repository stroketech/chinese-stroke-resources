# China Stroke Tools — static navigator preview

This is a first implementation of issues #17–#20 and #23. It is deliberately dependency-free and source-only: existing repository data powers both locale pages, and the original guides remain on GitHub with their review caveats. The site does not independently certify catalog evidence or publish individual clinical advice. It does not launch an AI assistant or collect any data. The production domain is planned, not verified.

## Build and preview locally

From the repository root:

```sh
python3 web/build.py
python3 -m unittest discover -s web -p 'test_*.py' -v
python3 -m http.server 8080 --bind 127.0.0.1 --directory web/dist
```

Visit http://127.0.0.1:8080/ and /en/. Host the contents of web/dist only after approval. The generated preview robots.txt blocks crawling deliberately; review the production crawl policy before launch. The sitemap contains the two locale routes and category routes with at least three catalog entries. Smaller category pages are marked noindex, follow pending editorial review. No deployment, external scripts, accounts, analytics, external fonts, model calls or hosted CI is configured.

## MVP behavior

- All catalog source cards are static HTML in both locales, including stable source IDs, original links and check dates. Search and filters run in the browser without logging or transmitting terms. The small alias list is a starting point rather than full Chinese segmentation.
- Navigation cards link to the current repository guides. No unreviewed guide content is silently republished. Sources retain link-only rights. The source export is derived from the catalog and no asset licensing is inferred.
- Responsive styles use a single column on narrow screens, larger touch controls, a skip link, focus indicators, and print styling. Verify with human accessibility testing before public launch.
- Canonicals and reciprocal hreflang, Open Graph descriptions and sitemap are generated. Both languages also have static category routes with distinct titles and locale links; individual source-detail routes, social image, structured data, reviewed content rendering, regional navigation, source ranking and SEO/crawler registration remain backlog items.
- Contribution links can initiate public GitHub corrections; the interface warns not to include patient data. Public source links may lead outside the project. No live hospital routing, endorsement or availability is implied.

## Before public launch

Review clinical copy and naming in both languages; check plain-language accessibility, links, source aging and approval status; decide licensing, hosting, production crawler policy and privacy review; verify actual mainland accessibility. Do not introduce automated hosted CI or paid services without prior approval, consistent with CONTRIBUTING.md.

## Province discovery and language matching

- Both locale versions now generate one route per mainland province-level jurisdiction (31 × 2), plus regional browse links. These pages are noindex pending independent editorial/coverage review. They are not emergency routing tools or a representation of complete service coverage.
- `geography.py` maps exact existing catalog jurisdiction labels (including known city labels) to stable province IDs. Unrecognized, international, Hong Kong, and nationwide scopes are not guessed or copied to provinces. The separate `data/geography.json` export links source IDs to region IDs and includes the ledger's batch-specific named-record counts. Multiple-region sources can be listed in multiple regions; source counts are not facility counts.
- The build reads `directory/coverage.md`, preserving its own audit meaning. Zero catalog entries does not mean no local services. Future map layers must consume this geographic index, verify licensed geometry and jurisdiction-specific boundaries, and undergo accessibility review.
- Search now supports selected Simplified/Traditional spelling aliases, unspaced Chinese combinations, full-width normalization, bilingual terminology and simple pinyin aliases. These are retrieval aids only, not a Traditional Chinese UI or clinical translation. No locale inference from IP. Native-language search relevance and full locale review remain outstanding.
- Run `node web/test_search.js` for the dependency-free alias regression fixtures, in addition to the Python tests.

## Parent brand
The directory uses the official [Stroke Technology brain mark](https://www.stroke.technology/assets/stroketechbrainlogo.png), a compact local PNG, and the parent brand’s teal-and-mint styling. The browser icon and footer use the same local asset. This is an editorial project identity, not a clinical endorsement or independent licensing grant. No fonts, images, or scripts load from the parent site.

## Deployment handoff
See [Vercel setup and launch checks](DEPLOY.md). The generated site is ready for the project owner to deploy from main. Indexing requires an explicit production setting; previews remain crawl-blocked.

## 浏览偏好 / Browser-only browse preferences

The bilingual navbar on the source and organization lists offers an optional browsing role and one of 31 explicit mainland regions. Selecting both moves exact region matches first, then orders by catalog topic within that region. Broader and nationwide entries remain visible. Search and explicit filters still decide what is shown; clearing preferences restores the default order without clearing search. This is browsing order, not a clinic ranking, triage, a referral, or eligibility advice.

No sign-in, IP lookup, browser geolocation, cookies, telemetry, or request is needed. On a province page, the user can choose that page’s region instead of selecting it manually. Preferences stay in the current tab by default (including reload); the optional Remember toggle uses browser local storage. Clear preferences removes the current tab’s settings and the browser-remembered setting when storage permits. Other open lists refresh their remembered settings without resetting search or an independent tab-only choice. The control reports partial storage failures. Do not remember settings on a shared device. Clicking an explicit regional page link is ordinary navigation, not transmission of the saved profile. Browsing without JavaScript is unchanged.

`node --test web/test_preferences.js` exercises ordering, fallback and stored-value validation. The browser journey in `web/qa/preferences.cjs` checks application, persistence, filters, storage-disabled and no-JavaScript browsing.
