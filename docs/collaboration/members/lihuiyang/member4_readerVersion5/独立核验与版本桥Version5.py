"""Member-four independent formulas; original handoff, old model and decisions are read-only."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from statistics import NormalDist
import json,math,csv,sys,importlib.util,copy
getcontext().prec=50
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
P=HERE/'候选模型源/模型与底表'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
M=read(P/'模型.json');inp=read(P/'inputs.json');base=M['scenarios']['base'];bridge=M['asof_bridge']
old=read(ROOT/'报告留存处/柏楚电子证券投资图册11.26新版/第四轮/模型.json');o=next(x for x in old['results'] if x['scenario']=='基准')
fact=lambda k:D(inp['facts'][k]['value'])
ba={k:v['value'] for k,v in inp['bridge_assumptions'].items()}
cc=base['dcf']['capital_cost'];rf=D(cc['rf']);shares=D(inp['shares'])/1000000
checks=[]
def equal(x,y,label,tol='1e-8'):
 delta=D(str(x))-D(str(y));assert abs(delta)<D(tol),(label,str(delta));checks.append(dict(item=label,residual=str(delta)))
def employee(price):
 dividend=float(D('.582')/(1+rf)**(D(4)/365));total=0.0
 for a in inp['employee_claims']:
  s=max(float(price)-dividend,1e-9);k=float(a['strike'])-.582;t=float(a['remaining_years']);v=float(ba['employee_volatility']);q=float(ba['employee_dividend_yield'])
  d1=(math.log(s/k)+(float(rf)-q+v*v/2)*t)/(v*math.sqrt(t));d2=d1-v*math.sqrt(t)
  call=s*math.exp(-q*t)*NormalDist().cdf(d1)-k*math.exp(-float(rf)*t)*NormalDist().cdf(d2)
  total+=max(call,0)*float(a['shares'])*float(a['past_service_fraction'])/1e6
 return D(str(total))
def equity_from_ev(ev,nci):
 pre=D(ev)+sum(D(bridge[k]) for k in ['liquid_pool_cutoff','illiquid_financial_value_proxy','nonoperating_other_ar_value_proxy'])-sum(D(bridge[k]) for k in ['minimum_operating_cash','short_debt_cutoff','lease_debt_cutoff','financial_endorsement_proxy'])-D(nci)
 lo=D(0);hi=pre/shares
 for _ in range(100):
  p=(lo+hi)/2
  if p*shares+employee(p)>pre:hi=p
  else:lo=p
 return (lo+hi)/2
rf0=D('.015965');erp=D('.0514');assetbeta=D('1.33');debtw=D('.001');shield=D('.15')
beta=assetbeta*(1+(1-shield)*debtw/(1-debtw));ke=rf0+beta*erp;w=(1-debtw)*ke+debtw*(rf0+D('.014'))*(1-shield)
equal(w,cc['wacc'],'independent WACC')
case_checks=[]
base_np27=D(base['core']['annual'][0]['nopat'])+(D(base['enterprise']['adjustment_bridge'][1]['gross_support'])-D(base['enterprise']['adjustment_bridge'][1]['bank_fee']))*(1-D(base['core']['annual'][0]['tax_rate']))
for key,s in M['scenarios'].items():
 r=s['core']['annual'][0];a=s['adopted_core_assumptions'];start=s['core']['group_estimates_2026']
 rev=sum(D(g['revenue'])*(1+D(a['group_growth']['value'][i][0])) for i,g in enumerate(start));equal(rev,r['revenue'],key+' revenue from 2026 groups and growth')
 ebit=rev-D(r['cost'])-sum(D(r[k]) for k in ['sales','admin','rd','surcharge','credit']);equal(ebit,r['core_ebit'],key+' EBIT composition')
 core=ebit*(1-D(r['tax_rate']))+D(r['da'])-D(r['cash_capex'])-D(r['lease_resource_additions'])-D(r['delta_nwc'])
 equal(core,r['core_fcff_excluding_support'],key+' 2027 core cash')
 er=s['enterprise']['adjustment_bridge'][1];full=core+D(er['gross_support'])*(1-D(r['tax_rate']))-D(er['support_receivable_change'])-D(er['delta_u'])+D(er['other_necessary_adjustment'])
 first=s['valuation_cash']['cash_schedule'][1];fc=full-D(first['delta_operating_cash']);equal(fc,first['dcf_fcff'],key+' 2027 full cash')
 cash=s['valuation_cash']['cash_schedule'];last=s['dcf']['transition'][-1];st=s['valuation_cash']['stable_first'];g=D(s['valuation_cash']['terminal']['g']);ww=D(s['valuation_cash']['terminal']['wacc'])
 np36=D(last['nopat']);np37=D(st['nopat']);i36=np36-D(cash[-1]['dcf_fcff']);rr=(np37-np36)/i36
 equal(rr,st['new_return'],key+' incremental return includes minimum operating cash','1e-12')
 stable=np37*(1-g/rr);equal(stable,st['fcff'],key+' terminal FCFF')
 pv=sum(D(row['dcf_fcff'])/(1+ww)**(D(row['year']-2026)+D(49)/365) for row in cash)
 tv=stable/(ww-g)/(1+ww)**(D(10)+D(49)/365);ev=pv+tv;equal(ev,s['valuation_cash']['terminal']['operating_value'],key+' operating EV')
 np27=ebit*(1-D(r['tax_rate']))+(D(er['gross_support'])-D(er['bank_fee']))*(1-D(r['tax_rate']))
 nci=max(D(bridge['nci_book_cutoff']),fact('nci_profit_9m')*365/273/ke*np27/base_np27)
 equal(nci,s['equity_bridge']['nci_value_proxy'],key+' NCI scaling')
 price=equity_from_ev(ev,nci);equal(price,s['equity_bridge']['per_share'],key+' ordinary share value','1e-9')
 case_checks.append(dict(scenario=key,revenue_2027=rev,core_ebit_2027=ebit,fcff_2027=fc,terminal_fcff=stable,incremental_return=rr,pv_explicit=pv,pv_terminal=tv,operating_value=ev,per_share=price))
cash=base['valuation_cash']['cash_schedule'];np36=D(base['dcf']['transition'][-1]['nopat']);np37=D(base['valuation_cash']['stable_first']['nopat']);g=D('.02')
neutral_exp=sum((np36*(1-g/w) if row['year']==2036 else D(row['dcf_fcff']))*D(row['discount_factor']) for row in cash)
neutral_ev=neutral_exp+np37*(1-g/w)/(w-g)*D(cash[-1]['discount_factor']);neutral_p=equity_from_ev(neutral_ev,base['equity_bridge']['nci_value_proxy'])
equal(neutral_p,M['no_incremental_excess_return']['per_share'],'incremental return equals WACC diagnostic','1e-9')
old_eq=D(str(o['equity']));old_shares=D(str(old['base']['shares']));old_ev=D(str(o['ev']));new_ev=D(base['valuation_cash']['terminal']['operating_value']);new_eq=D(base['equity_bridge']['ordinary_equity_value'])
bridge_steps=[dict(item='旧年末条件值',value=old_eq/old_shares,delta=D(0)),dict(item='仅作新股数的机械分母隔离',value=old_eq/shares,delta=old_eq/shares-old_eq/old_shares),dict(item='经营价值范围与路径净差',value=(new_ev+old_eq-old_ev)/shares,delta=(new_ev-old_ev)/shares),dict(item='权益桥和权利净差',value=new_eq/shares,delta=((new_eq-new_ev)-(old_eq-old_ev))/shares)]
equal(sum(x['delta'] for x in bridge_steps)+bridge_steps[0]['value'],new_eq/shares,'mechanical bridge closure','1e-10')
# Compare all shared FY2025 historical facts against the historical financial source used by member two.
with (ROOT/'报告留存处/柏楚电子证券投资图册11.26新版/第一轮/清洗底表.csv').open(encoding='utf-8-sig',newline='') as f:cells=list(csv.DictReader(f))
hist=read(P/'冻结输入/base_inputs.json')['facts']['FY25'];history=[]
for k,info in hist.items():
 hit=[r for r in cells if r['报告年度']=='2025' and r['列角色']=='本期' and r['原行']==info['row'] and r['标准值']]
 matches=[r for r in hit if D(r['标准值'])==D(info['value'])]
 assert matches,(k,info['row']);history.append(dict(key=k,value=info['value'],cell=matches[0]['单元ID'],matched=True))
result=dict(execution_date='2026-11-30',confirmation_date='2026-11-29',actor='member-four primary Agent, separate formulas; not independent review Agent or human approval',cases=case_checks,checks=checks,historical_shared_facts=history,neutral_return_per_share=neutral_p,old_to_new_bridge=bridge_steps,old_20_percent_decision_scope='old model only; no approval of candidate derived 27.96%',candidate_primary_adoption='N1-C confirmed 2026-11-30: no new primary model designated',bridge_limit='denominator isolation is mechanical, not a capitalization-adjusted same-date price; EV and bridge differences cannot uniquely be decomposed into growth, WACC or information effects')
(HERE/'独立核验与版本桥Version5.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8',newline='\n')
print(json.dumps(result,ensure_ascii=False,default=str)[:8500])
