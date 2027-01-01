# Navigator browser QA / 浏览器测试

No hosted workflow was added. Build the checkout and serve `web/dist` on loopback. Use an existing local Playwright install; optional environment variables `PLAYWRIGHT_MODULE` and `BROWSER_EXECUTABLE` choose already-installed tooling.

```sh
python web/build.py
python -m http.server 8762 --bind 127.0.0.1 --directory web/dist
# Second shell:
node web/qa/reflow.cjs
```

Set `QA_SCREENSHOTS=1` for local screenshots and an English print PDF. For larger local fixtures set `QA_EXPECT_COUNT=500` after building a disposable copy with synthetic catalog rows. Do not put fixture records into the public catalog. Stock-browse parity is tested with JavaScript disabled.

发现问题：英文首页在 320 像素宽、根字号放大至 200% 时，首屏网格被按钮内容撑至 365 像素，造成横向滚动。限制网格与按钮最小宽度，并允许文字换行；没有隐藏溢出来掩盖问题。

Observed on Chromium 158.0.8127.0: English hero widened the 320 px layout to 365 px at 200% root text with 500 synthetic/source records. The change fixes intrinsic sizing and allows wrapping without hiding overflow. A root text override is a stress check, not native OS text scaling. Device Safari/Chrome, real assistive technologies, full contrast review, 400% browser zoom and actual paper review remain unchecked. The print PDF confirms CSS does not clip the document to one screen, not that a 60-page full catalog is the preferred print experience.

With the same local server and browser, run `node web/qa/benefit-clock.cjs`.
This exercises both languages at seven widths with normal and doubled text,
a simulated China midnight in a Los Angeles browser, page restoration,
visibility changes, and the dated fallback with scripts disabled.
The optional same-origin clock uses device time and never opens intake.
