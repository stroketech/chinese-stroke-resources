# Deploy China Stroke Resources / 部署中文卒中资源库

## Vercel import

1. Merge the reviewed website PR to `main`, then import `stroketech/chinese-stroke-resources` in the intended Vercel project. Use the repo root, not `web/`, because the builder reads `catalog/` and `directory/`.
2. Choose **Other**. Root `vercel.json` sets **build** to `python3 web/build.py` and **output** to `web/dist`. No credentials, packages, database, analytics, hosted GitHub Actions, or application API are needed. The PR branch is excluded from Vercel Git deployment; `main` is not.
3. Add `china.stroke.tools` to that Vercel project and use the DNS value shown for that exact project and domain. Do not reuse instructions from the GCC pitch subdomain. Verify HTTPS and the correct deployment commit in Vercel.
4. Smoke-test `/` (Simplified Chinese), `/en/`, one category and province reached from the UI, search/reset, GitHub contribution links, and the local browser icon. Check the site on at least one mainland China network before advertising mainland accessibility. This branch does not demonstrate that access.
5. Once canonical/hreflang, emergency wording, and the public content scope are approved, add `CHINA_STROKE_ALLOW_INDEXING=1` in **Production** only and redeploy. Until then, `robots.txt` disallows crawling. Even if mistakenly set on Preview, the build only enables indexing when Vercel reports `VERCEL_ENV=production`. That opt-in retains existing page-level noindex for thin categories and initial province pages; the sitemap excludes those routes. Robots controls crawling, not privacy or access control.

Local smoke:
```sh
python3 web/build.py
python3 -m unittest discover -s web -p 'test_*.py'
node web/test_search.js
python3 -m http.server 8080 --bind 127.0.0.1 --directory web/dist
```

No deploy or DNS changes are made by the local build. No clinical draft is silently republished: the app links to the original guides and shows the source context.
