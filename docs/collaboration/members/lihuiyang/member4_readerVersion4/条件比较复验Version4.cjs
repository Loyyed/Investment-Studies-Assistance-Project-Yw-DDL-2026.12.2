const fs=require('fs'),path=require('path'),assert=require('assert');
const root=path.resolve(__dirname,'../../../../..');
const folder=path.join(root,'报告留存处','柏楚电子证券投资图册11.26新版','第四轮');
const model=JSON.parse(fs.readFileSync(path.join(folder,'模型.json'),'utf8'));
const before=fs.readFileSync(path.join(folder,'模型.json'));
const {calculate}=require(path.join(folder,'calculator.js'));
const candidates=JSON.parse(fs.readFileSync(path.join(__dirname,'定向补证与条件复算Version4.json'),'utf8'));
const results=[];
for(const row of candidates.roic_candidates){
 const copy=structuredClone(model);copy.cases['基准'].roic=Number(row.roic);
 const result=calculate(copy,'基准',.085,.02,0,0,1);
 const residual=result.price-Number(row.same_roic_in_last_three_explicit_years_price);
 assert(Math.abs(residual)<1e-9,{roic:row.roic,residual});
 results.push({roic:row.roic,decimal:Number(row.same_roic_in_last_three_explicit_years_price),javascript:result.price,residual});
}
assert(before.equals(fs.readFileSync(path.join(folder,'模型.json'))));
const out={status:'passed',actor:'Codex primary Agent, comparison of separate arithmetic paths; not independent reviewer',date:'2026-11-29',scope:'ROIC candidates only, no team model or file modified',results,humanConfirmation:false};
const dest=path.join(root,'.local/member4-v4-qa');fs.mkdirSync(dest,{recursive:true});fs.writeFileSync(path.join(dest,'条件比较复验Version4.json'),JSON.stringify(out,null,2),'utf8');
console.log(JSON.stringify(out));
