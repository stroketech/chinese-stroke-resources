const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');

(async()=>{
 const browser=await chromium.launch({...(process.env.BROWSER_EXECUTABLE ? {executablePath:process.env.BROWSER_EXECUTABLE} : {})});
 const base=(process.env.QA_URL || 'http://127.0.0.1:8762').replace(/\/$/,'');
 const screenshots=process.env.QA_SCREENSHOTS==='1';
 const cases=[[320,780],[360,800],[375,812],[390,844],[768,1024],[1280,800],[844,390]];
 console.log('Chromium',browser.version());let queries=0;
 for(const [width,height] of cases) for(const [lang,q] of [['','康复'],['en/','rehab']]){
  const page=await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});
  await page.goto(base+'/'+lang);await page.locator('#query').waitFor({state:'visible'});
  const n=await page.locator('.source:visible').count();
  const box=await page.evaluate(()=>({scroll:document.documentElement.scrollWidth,width:innerWidth}));
  assert.equal(box.scroll,box.width,`overflow ${lang} ${width}`);
  assert(n>0); if(process.env.QA_EXPECT_COUNT)assert.equal(n,Number(process.env.QA_EXPECT_COUNT));
  assert.equal(await page.locator('#count').getAttribute('role'),'status');
  for(const el of await page.locator('.filters input,.filters select,.filters button').all())assert((await el.boundingBox()).height>=44,'small filter control');
  await page.keyboard.press('Tab');assert.equal(await page.locator(':focus').getAttribute('href'),'#main');
  await page.locator('#query').fill(q);
  const n2=await page.locator('.source:visible').count();assert(n2>0&&n2<n);queries++;
  await page.locator('#category').selectOption('rehab');const small=await page.locator('.source:visible').count();assert(small>=0&&small<=n2);
  await page.locator('#query').fill('zznoresultszz');assert(await page.locator('#empty').isVisible());
  await page.locator('#reset').click();assert.equal(await page.locator('.source:visible').count(),n);assert.equal(await page.locator(':focus').getAttribute('id'),'query');
  assert.equal(await page.locator('#contribute a[href*="issues"]').count(),2);
  if(screenshots&&width===390&&lang===''){await page.screenshot({path:'home-mobile.png'});await page.locator('#guides').scrollIntoViewIfNeeded();await page.screenshot({path:'guides-mobile.png'});await page.locator('#query').fill(q);await page.screenshot({path:'filters-mobile.png'});await page.locator('#query').fill('zznoresultszz');await page.screenshot({path:'empty-mobile.png'});await page.locator('#contribute').scrollIntoViewIfNeeded();await page.screenshot({path:'contribute-mobile.png'});}
  if(width===1280&&lang==='en/') {await page.emulateMedia({media:'print'});assert.equal(await page.locator('.filters').isVisible(),false);if(screenshots)await page.pdf({path:'en-print.pdf',format:'A4',printBackground:true});}
  await page.emulateMedia({media:'screen'});
  await page.addStyleTag({content:'html {font-size: 200% !important}'});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width,'root-text stress '+lang+' '+width);
  await page.close();
 }
 for(const lang of ['', 'en/']){
  const page=await browser.newPage({javaScriptEnabled:false,viewport:{width:320,height:780}});
  await page.goto(base+'/'+lang);assert((await page.locator('.source:visible').count())>0);assert.equal(await page.locator('.filters').isVisible(),false);assert(await page.locator('#guides a').count()>0);await page.close();
 }
 await browser.close();console.log(queries,'responsive locale journeys passed plus two no-JS checks');
})().catch(e=>{console.error(e);process.exit(1)});
