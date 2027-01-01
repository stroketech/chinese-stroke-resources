const assert = require('node:assert/strict');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.QA_URL || 'http://127.0.0.1:8762';
const midnight = Date.parse('2027-01-01T00:00:00+08:00');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.BROWSER_EXECUTABLE});
  try {
    for (const lang of ['', 'en/']) {
      const page = await browser.newPage({timezoneId:'America/Los_Angeles', isMobile:true});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.clock.install({time:new Date(midnight - 60000)});
      await page.clock.pauseAt(new Date(midnight - 1));
      for (const path of ['benefits/', 'next-steps/']) {
        await page.goto(base + '/' + lang + path);
        if (path === 'next-steps/') await page.locator('#sz-eldercare-voucher-2026 summary').click();
        for (const width of [320,360,375,390,412,768,844]) {
          await page.setViewportSize({width,height:width===844?390:800});
          for (const scale of [100,200]) {
            await page.evaluate(n => document.documentElement.style.fontSize = n+'%', scale);
            assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth), width,
                         lang+path+' '+width+'px at '+scale+'%');
          }
        }
      }
      await page.goto(base + '/' + lang + 'benefits/');
      const voucher = page.locator('#panjin-eldercare-expiry-2026 [data-cutoff]');
      const collection = page.locator('#jilin-premium-collection-2027 [data-cutoff]');
      assert.equal(await voucher.getAttribute('data-cutoff'), String(midnight));
      // Replay a pre-boundary cached page even when built in a later year.
      await page.locator('[data-cutoff]').evaluateAll(nodes => nodes.forEach(n => n.textContent='pending'));
      await page.clock.runFor(1);
      assert.match(await voucher.innerText(), lang ? /expired/ : /失效/);
      assert.match(await collection.innerText(), lang ? /collection ended/ : /缴费期已过/);
      for (const event of ['pageshow','visibilitychange']) {
        await voucher.evaluate((el, type) => {
          el.textContent='pending';
          (type==='pageshow'?window:document).dispatchEvent(new Event(type));
        }, event);
        assert.match(await voucher.innerText(), lang ? /expired/ : /失效/);
      }
      await page.goto(base + '/' + lang + 'next-steps/');
      assert.match(await page.locator('#sz-eldercare-voucher-2026 [data-cutoff]').textContent(),
                   lang ? /expired/ : /失效/);
      assert.deepEqual(errors, []);
      await page.close();
      const offline = await browser.newPage({javaScriptEnabled:false,viewport:{width:320,height:800}});
      await offline.goto(base + '/' + lang + 'benefits/');
      assert.match(await offline.locator('#panjin-eldercare-expiry-2026').innerText(), /2027-01-01 00:00/);
      await offline.close();
    }
    console.log('56 layout checks, bilingual midnight, resume and no-script fallback passed');
  } finally { await browser.close(); }
})().catch(e => {console.error(e); process.exitCode=1;});
