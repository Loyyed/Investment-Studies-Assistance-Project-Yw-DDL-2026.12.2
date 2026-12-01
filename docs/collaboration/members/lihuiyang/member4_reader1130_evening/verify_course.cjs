const fs=require('fs/promises'),path=require('path'),{pathToFileURL,fileURLToPath}=require('url'),assert=require('assert');
const {chromium}=require(require('node:module').createRequire('C:/Users/Administrator/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/noop.cjs').resolve('playwright'));const ROOT=path.resolve(__dirname,'../../../../..'),NAME='柏楚电子证券投资图册11.30日晚新版';
const target=process.argv[2]?path.resolve(process.argv[2]):path.join(ROOT,'报告留存处',NAME,'index.html'),folder=path.dirname(target),label=process.argv[3]||'worktree';
const OUT=process.env.READER_QA_OUT||path.join(ROOT,'.local/member4-v5-qa');
(async()=>{
 await fs.mkdir(OUT,{recursive:true});const browser=await chromium.launch({executablePath:process.env.BROWSER_EXECUTABLE||'C:/Users/Administrator/AppData/Local/ms-playwright/chromium-1097/chrome-win/chrome.exe',headless:true});
 const ctx=await browser.newContext({offline:true}),page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));const widths=[];
 for(const width of [1440,390,320]){
  await page.setViewportSize({width,height:1000});await page.goto(pathToFileURL(target).href,{waitUntil:'load'});
  const r=await page.evaluate(()=>({width:innerWidth,documentWidth:document.documentElement.scrollWidth,images:[...document.images].filter(x=>x.complete&&x.naturalWidth).length,chapters:document.querySelectorAll('section[id^="ch"]').length,routes:[...document.querySelectorAll('.reader-route a')].map(a=>({href:a.hash,bottom:a.getBoundingClientRect().bottom,right:a.getBoundingClientRect().right}))}));
  assert(r.documentWidth===width&&r.images===18&&r.chapters===11,JSON.stringify(r));assert(r.routes.every(x=>x.bottom<1000&&x.right<=width));widths.push(r);
  await page.screenshot({path:path.join(OUT,label+'-首页-'+width+'Version5.png')});
 }
 const profile=JSON.parse(await fs.readFile(path.join(folder,'readerModelVersion5.json'),'utf8')),M=JSON.parse(await fs.readFile(path.join(folder,'候选模型/模型与底表/模型.json'),'utf8'));
 const {calculate}=require(path.join(folder,'calculatorVersion5.js'));const numeric=[];
 for(const key of ['stress','base','improve']){
  const z=calculate(profile,key,profile.wacc,.02,'derived'),expected=Number(M.scenarios[key].equity_bridge.per_share);assert(Math.abs(z.price-expected)<1e-6,{key,z,expected});
  await page.locator('#case5').selectOption(key);assert((await page.locator('#result5').textContent()).includes(expected.toFixed(2)));numeric.push({key,expected,calculated:z.price,residual:z.price-expected});
 }
 await page.locator('#reset5').click();await page.locator('#return5').selectOption('wacc');const neutral=calculate(profile,'base',profile.wacc,.02,'wacc');assert(Math.abs(neutral.price-Number(M.no_incremental_excess_return.per_share))<1e-6);assert((await page.locator('#result5').textContent()).includes('44.51'));
 for(const row of M.sensitivity){const z=calculate(profile,'base',Number(row.wacc),Number(row.g),'derived');assert(Math.abs(z.price-Number(row.per_share))<1e-6,{row,z});}
 await page.locator('#wacc5').fill('1');assert(await page.locator('#years5 tr').count()===0);await page.locator('#reset5').click();assert(await page.locator('#years5 tr').count()===11);
 for(const key of ['structure2024','structure2025','cash2022','cash2025']){await page.locator('button[data-select="'+key+'"]').click();assert(await page.locator('figure[data-chart="'+key+'"]').isVisible(),key);}
 const missing=[],anchorMissing=[];let local=0,external=0;
 for(const href of await page.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.href))){const u=new URL(href);if(u.protocol!=='file:'){external++;continue;}const hash=decodeURIComponent(u.hash.slice(1));u.hash='';const f=fileURLToPath(u);try{await fs.stat(f)}catch{missing.push(href);continue;}local++;if(hash&&f===target&&!await page.locator('[id="'+hash+'"]').count())anchorMissing.push(href);}
 assert(!missing.length,missing);assert(!anchorMissing.length,anchorMissing);assert(!errors.length,errors);
 const review=await ctx.newPage();const reviewWidths=[];
 for(const width of [1440,390,320]){await review.setViewportSize({width,height:1000});await review.goto(pathToFileURL(path.join(folder,'审阅入口.html')).href);const w=await review.evaluate(()=>document.documentElement.scrollWidth);assert(w===width,{width,w});reviewWidths.push({width,documentWidth:w});await review.screenshot({path:path.join(OUT,label+'-审阅-'+width+'Version5.png')});}
 const result={status:'passed',label,date:'2026-12-01',offline:true,widths,reviewWidths,casePrices:numeric,neutralPrice:neutral.price,sensitivityCells:15,localLinks:local,externalLinks:external,missing,anchorMissing,errors,controls:'candidate scenarios, WACC/g, return diagnostic, reset, invalid clearing, year switches; old calculator absent',primaryModel:'not designated under N1-C'};
 await fs.writeFile(path.join(OUT,'浏览器验收-'+label+'Version5.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
