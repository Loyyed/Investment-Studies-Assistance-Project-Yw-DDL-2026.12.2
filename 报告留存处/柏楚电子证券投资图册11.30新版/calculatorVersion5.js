/* Local sensitivity of the delivered candidate. No old-model inputs or automatic adoption. */
(function(root){
function cdf(x){const a=Math.abs(x),t=1/(1+.2316419*a),p=.3989422804014327*Math.exp(-a*a/2)*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return x>=0?1-p:p;}
function employee(m,price){let sum=0;const div=.582/Math.pow(1+m.rf,4/365);for(const a of m.employee){const s=Math.max(price-div,1e-9),k=Number(a.strike)-.582,t=Number(a.remaining_years),v=m.vol,q=m.dividendYield;const d1=(Math.log(s/k)+(m.rf-q+v*v/2)*t)/(v*Math.sqrt(t)),d2=d1-v*Math.sqrt(t);sum+=Math.max(0,s*Math.exp(-q*t)*cdf(d1)-k*Math.exp(-m.rf*t)*cdf(d2))*Number(a.shares)*Number(a.past_service_fraction)/1e6;}return sum;}
function calculate(m,name,wacc,g,mode='derived'){
 const s=m.cases[name];if(!s||!Number.isFinite(wacc)||!Number.isFinite(g)||g<0||wacc<=g)throw Error('请保持必要回报率大于稳定增长率，增长率不小于零。');
 const r=mode==='wacc'?wacc:s.derivedReturn;if(r<=g)throw Error('新增回报须大于增长率，方能使用本诊断。');
 let explicit=0;const rows=s.cash.map((x,i)=>{const cash=i===s.cash.length-1?s.nopat2036*(1-g/r):Number(x.fcff),pv=cash/Math.pow(1+wacc,x.time);explicit+=pv;return {year:x.year,cash,pv};});
 const stable=s.nopat2036*(1+g)*(1-g/r),terminal=stable/(wacc-g)/Math.pow(1+wacc,s.cash.at(-1).time),ev=explicit+terminal,pre=ev+m.nonopBeforeNci-s.nci;
 let lo=0,hi=Math.max(1,pre/m.shares);for(let i=0;i<90;i++){const p=(lo+hi)/2;if(p*m.shares+employee(m,p)>pre)hi=p;else lo=p;}
 const price=(lo+hi)/2;return {price,ev,explicit,terminal,stable,return:r,employee:employee(m,price),rows,mode};
}
const api={calculate};if(typeof module!=='undefined')module.exports=api;else root.CandidateVersion5=api;
})(typeof window!=='undefined'?window:globalThis);
