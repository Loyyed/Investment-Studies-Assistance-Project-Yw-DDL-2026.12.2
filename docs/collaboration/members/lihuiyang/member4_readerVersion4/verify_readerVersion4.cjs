const fs=require('node:fs/promises'),path=require('node:path'),{pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('playwright');
const ROOT=path.resolve(__dirname,'../../../../..'),NAME='柏楚电子证券投资图册11.26新版Version4';
const original=path.join(ROOT,'报告留存处/柏楚电子证券投资图册11.26新版/index.html');
const target=process.argv[2]?path.resolve(process.argv[2]):path.join(ROOT,'报告留存处',NAME,'indexVersion4.html');
const label=process.argv[3]||'worktree';
const OUT=process.env.READER_QA_OUT?path.resolve(process.env.READER_QA_OUT):path.join(ROOT,'.local/member4-v4-qa');
const assert=(condition,info)=>{if(!condition)throw Error(JSON.stringify(info))};
function slug(s){return s.toLowerCase().replace(/[^\p{L}\p{N}\p{M}_ -]/gu,'').replace(/ /g,'-')}
(async()=>{
 await fs.mkdir(OUT,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.BROWSER_EXECUTABLE||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 const context=await browser.newContext({offline:true});const page=await context.newPage(),errors=[];
 page.on('pageerror',error=>errors.push(error.message));const widths=[];
 for(const width of [1440,390,320]){
  await page.setViewportSize({width,height:1000});
  if(false){
   await page.goto(pathToFileURL(original).href,{waitUntil:'load'});
   await page.screenshot({path:path.join(OUT,'改前-'+width+'Version4.png')});
  }
  await page.goto(pathToFileURL(target).href,{waitUntil:'load'});
  const result=await page.evaluate(()=>({width:innerWidth,documentWidth:document.documentElement.scrollWidth,images:[...document.images].filter(x=>x.complete&&x.naturalWidth).length,chapters:document.querySelectorAll('section[id^="ch"]').length,help:document.querySelectorAll('.controls small[id^="help-"]').length,figureNotes:document.querySelectorAll('.figure-reading,figure[data-reader-chart] figcaption').length,routes:[...document.querySelectorAll('.reader-route a')].map(x=>{const r=x.getBoundingClientRect();return {href:x.getAttribute('href'),x:r.x,y:r.y,right:r.right,bottom:r.bottom}})}));
  assert(result.documentWidth===width&&result.images===17&&result.chapters===11&&result.help===6&&result.figureNotes===17,result);
  assert(result.routes.length===3&&result.routes.every(r=>r.x>=0&&r.right<=width&&r.y>=0&&r.bottom<1000),result.routes);
  await page.screenshot({path:path.join(OUT,label+'-首页-'+width+'Version4.png')});
  assert(await page.locator('a[href^="http"]:not([data-requires-network])').count()===0,'external sources must be marked online');
  await page.addStyleTag({content:'html{scroll-behavior:auto!important}'});
  for(const hash of ['#ch07','#ch06','#ch09']){
   await page.locator('.reader-route a[href="'+hash+'"]').click();
   await page.waitForFunction(hash=>{const r=document.querySelector(hash).getBoundingClientRect();return r.top>=0&&r.top<innerHeight},hash);
  }
  await page.locator('#calculator').scrollIntoViewIfNeeded();
  await page.screenshot({path:path.join(OUT,label+'-参数-'+width+'Version4.png')});
  widths.push(result);
 }
 const folder=path.dirname(target),M=JSON.parse(await fs.readFile(path.join(folder,'第四轮/模型.json'),'utf8'));
 const embedded=await page.locator('#model-data').textContent();assert(JSON.stringify(JSON.parse(embedded))===JSON.stringify(M),'embedded model differs');
 const {calculate}=require(path.join(folder,'第四轮/calculator.js'));
 const samples=JSON.parse(await fs.readFile(path.join(folder,'第四轮/交互比对样本.json'),'utf8'));
 const comparisons=[];
 for(const sample of samples){
  await page.locator('#case').selectOption(sample.name);
  for(const [id,value] of [['wacc',sample.wacc*100],['growth',sample.g*100],['margin',sample.margin*100],['days',sample.days],['cap',sample.cap]])await page.locator('#'+id).fill(String(value));
  const expected=calculate(M,sample.name,sample.wacc,sample.g,sample.margin,sample.days,sample.cap);
  const text=await page.locator('#calcResult').textContent();assert(text.includes(expected.price.toFixed(2)),{sample,text,expected:expected.price});
  assert(Math.abs(expected.price-sample.price)<1e-9,{sample,expected});
  assert(await page.locator('#calctable tr').count()===10,'year row count');
  comparisons.push({scenario:sample.name,price:expected.price,expected:sample.price,residual:expected.price-sample.price});
 }
 await page.locator('#reset').click();assert((await page.locator('#calcResult').textContent()).includes('85.09'),'reset');
 await page.locator('#wacc').fill('1');assert((await page.locator('#calcResult').textContent()).includes('请保持'),'invalid warning');
 assert(await page.locator('#calctable tr').count()===0,'invalid input left stale yearly table');
 await page.locator('#reset').click();
 for(const key of ['structure2024','structure2025','cash2022','cash2025']){
  await page.locator('button[data-select="'+key+'"]').click();
  assert(await page.locator('figure[data-chart="'+key+'"]').isVisible(),key);
 }
 await page.locator('details:has(#query) summary').click();
 await page.locator('#query').fill('合同');assert(await page.locator('#raw-data tbody tr:visible').count()>0,'filter');await page.locator('#query').fill('');
 const urls=await page.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.href));const missing=[],pdfPages=[];let local=0,anchors=0,external=0;
 for(const href of urls){
  const u=new URL(href);if(u.protocol!=='file:'){external++;continue}
  const hash=decodeURIComponent(u.hash.slice(1));u.hash='';const file=fileURLToPath(u);local++;
  try{await fs.stat(file)}catch{missing.push(href);continue}
  if(hash.startsWith('page=')){pdfPages.push({file,page:Number(hash.slice(5))});continue}
  if(!hash)continue;anchors++;
  if(path.resolve(file)===path.resolve(target)){
   assert(await page.evaluate(id=>document.getElementById(id)!==null,hash),{missingHtmlAnchor:href});
  }else if(file.endsWith('.md')){
   const text=await fs.readFile(file,'utf8');const ids=[...text.matchAll(/<a[^>]+(?:id|name)="([^"]+)"/g)].map(x=>x[1]);
   const headings=[...text.matchAll(/^#{1,6} (.+)$/gm)].map(x=>slug(x[1]));
   assert(ids.includes(hash)||headings.includes(hash),{missingMarkdownAnchor:href});
  }
 }
 assert(missing.length===0,missing);
 const dupes=await page.evaluate(()=>{const ids=[...document.querySelectorAll('[id]')].map(x=>x.id);return ids.filter((x,i)=>ids.indexOf(x)!==i)});assert(dupes.length===0,dupes);
 assert(errors.length===0,errors);
 const review=await context.newPage(),reviewWidths=[];let reviewLinks=0;
 review.on('pageerror',error=>errors.push(error.message));
 const reviewFile=path.join(folder,'审阅入口Version4.html');
 for(const width of [1440,390,320]){
  await review.setViewportSize({width,height:1000});await review.goto(pathToFileURL(reviewFile).href,{waitUntil:'load'});
  const wide=await review.evaluate(()=>document.documentElement.scrollWidth);assert(wide===width,{reviewWidth:width,documentWidth:wide});
  assert(await review.locator('#D1').count()===1&&await review.locator('#D2').count()===1,'review choice anchors');
  await review.screenshot({path:path.join(OUT,label+'-审阅-'+width+'Version4.png')});
  await review.locator('nav a[href="#D2"]').click();assert(new URL(review.url()).hash==='#D2','review navigation');
  await review.locator('section table').nth(1).locator('tbody tr').nth(1).scrollIntoViewIfNeeded();
  await review.screenshot({path:path.join(OUT,label+'-选择-D2-'+width+'Version4.png')});
  await review.locator('details summary').click();assert(await review.locator('#human').count()===1,'human record anchor');
  reviewWidths.push({width,documentWidth:wide,cards:await review.locator('td[data-label]').count()});
 }
 for(const href of await review.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.href))){
  const u=new URL(href);if(u.protocol!=='file:')continue;
  const hash=decodeURIComponent(u.hash.slice(1));u.hash='';const file=fileURLToPath(u);reviewLinks++;
  await fs.stat(file);
  if(hash&&file===reviewFile)assert(await review.locator('[id="'+hash+'"]').count()===1,{reviewAnchor:href});
  else if(hash&&file.endsWith('.md')){
   const content=await fs.readFile(file,'utf8');
   assert(content.includes('id="'+hash+'"')||[...content.matchAll(/^#{1,6} (.+)$/gm)].some(x=>slug(x[1])===hash),{reviewMdAnchor:href});
  }
 }
 assert(errors.length===0,errors);
 const receipt={status:'passed',label,browser:'Microsoft Edge headless',offline:true,date:'2026-11-29',widths,reviewWidths,reviewLinks,modelSamples:comparisons,localLinks:local,anchorChecks:anchors,externalLinksMarked:external,pdfPages,missing,duplicateIds:dupes,pageErrors:errors,controls:'three entry links; 6 visible helps; 4 model samples; reset; invalid table clearing; years and source filter passed',humanConfirmation:false};
 await fs.writeFile(path.join(OUT,'实际验收-'+label+'Version4.json'),JSON.stringify(receipt,null,2),'utf8');
 console.log(JSON.stringify({...receipt,pdfPages:pdfPages.length,widths:widths.map(x=>({width:x.width,documentWidth:x.documentWidth,images:x.images}))}));
 await browser.close();
})().catch(error=>{console.error(error);process.exit(1)});
