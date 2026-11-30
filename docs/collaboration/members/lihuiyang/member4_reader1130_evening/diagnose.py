import sys,json,copy,importlib.util,csv
from decimal import Decimal as D,getcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];H=Path(__file__).parent
P=ROOT/'报告留存处/柏楚电子证券投资图册11.30新版/候选模型/模型与底表'
s=importlib.util.spec_from_file_location('candidate',P/'model.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
i=m.read(P/'inputs.json');b=m.asof_bridge(i);c,_=m.core_for(i['scenarios']['base']);e=m.enterprise_for(c,i['scenarios']['base']);np=m.operating_nopat_2027(c,e)
original=m.read(P/'模型.json');out=[];allpaths={}
def trial(label,reason,core=None,dcf=None,delta='0',bridge=None):
 case=copy.deepcopy(i['scenarios']['base']);case['story']=reason
 case.setdefault('core_overrides',{}).update(core or {});case.setdefault('dcf_overrides',{}).update(dcf or {})
 z=m.evaluate(i,case,bridge or b,np,D(delta));q=z['equity_bridge'];p=D(q['per_share']);allpaths[label]=z
 out.append(dict(候选=label,改动与依据=reason,每股元=str(p),较基准元=str(p-D(original['scenarios']['base']['equity_bridge']['per_share'])),收入2031百万元=str(z['core']['annual'][-1]['revenue']),FCFF2031百万元=str(z['valuation_cash']['cash_schedule'][5]['dcf_fcff']),NOPAT2037百万元=str(z['valuation_cash']['stable_first']['nopat']),范围='研究敏感性；非新主模型或用户采纳'))
trial('原基准','N1-C原输入及冻结公式不变')
trial('增长延长','2027—2031五组各+2个百分点，处于原0—15个百分点区间；费用弹性0.8，过渡逐年消退',delta='.02')
trial('组内毛利','稳定五组毛利各+1个百分点；检验净价与成本，须同规格净价和服务成本支持',dcf={'group_gm_terminal':[str(D(x)+D('.01')) for x in m.frozen('dcf_inputs')['assumptions']['group_gm_terminal']['value']]})
trial('费用效率','稳定销管研各降低0.5个百分点；检验可复用交付节省费用，非已证实节省',dcf={'fee_ratios_terminal':{'sales':'.065','admin':'.070','rd':'.160'}})
trial('维护尺度','维护/上年非租赁折旧从1降至0.9；缺维护拆分，以替换成本低10%作局部诊断',core={'maintenance_multiple':'.9'})
trial('资源较轻','2031已含项目形成资源，稳定非租赁净资源/收入从0.8降至0.5；用较轻资产路径检验补足假设',dcf={'net_fixed_assets_revenue_terminal':'.5'})
trial('支持延续','稳定支持强度4%改5%，介于原4%与历史约5.5155%；须资格和税基台账',dcf={'government_intensity_terminal':'.05'})
trial('税率延续','稳定税率20%改15%；高新主体续期且利润结构稳定的条件，支持仍按15%计税一次',dcf={'tax_terminal':'.15'})
trial('资本成本','ERP降50bp，g仍2%；按Rf、beta和债权权重重新推WACC',dcf={'erp':'.0464'})
trial('名义增长','g升至2.5%，2036五组也统一2.5%使2037与2038稳定衔接；利润、资本、占款、必要现金全重算',dcf={'terminal_g':'.025','group_growth':[[*r[:4],'.025'] for r in m.frozen('dcf_inputs')['assumptions']['group_growth']['value']]})
trial('联合轻资源交付','仅联合增长+2个百分点、稳定资源0.5和维护0.9；对应工艺复用而非广泛新厂扩张，不叠加毛利税率支持改善',core={'maintenance_multiple':'.9'},dcf={'net_fixed_assets_revenue_terminal':'.5'},delta='.02')
trial('联合交付负担','增长+2个百分点但稳定销管研合计增加1个百分点且资源0.9；检验新增收入的服务与投入负担',dcf={'fee_ratios_terminal':{'sales':'.075','admin':'.080','rd':'.165'},'net_fixed_assets_revenue_terminal':'.9'},delta='.02')
saved_days=i['bridge_assumptions']['minimum_cash_days']['value']
for days in ['20','40']:
 i['bridge_assumptions']['minimum_cash_days']['value']=days
 trial('必要现金'+days+'天','必要现金30天改'+days+'天；估值日储备与未来增量联动，缺最低资金台账，仅作现金代理敏感性',bridge=m.asof_bridge(i))
i['bridge_assumptions']['minimum_cash_days']['value']=saved_days
# 独立算术：不调用估值模型函数，从冻结结果直接逐行重算
checks={}
for key,z in original['scenarios'].items():
 cash=z['valuation_cash']['cash_schedule'];w=D(z['valuation_cash']['terminal']['wacc']);g=D(z['valuation_cash']['terminal']['g']);st=z['valuation_cash']['stable_first'];eq=z['equity_bridge']
 pv=sum(D(r['dcf_fcff'])/(1+w)**D(r['t_years']) for r in cash);tv=(D(st['nopat'])-D(st['net_reinvestment']))/(w-g)/(1+w)**D(cash[-1]['t_years']);ev=pv+tv
 equity=ev+sum(D(eq[k]) for k in ['excess_liquid_assets','illiquid_financial_assets','financial_other_receivable'])-sum(D(eq[k]) for k in ['short_debt','lease_debt','endorsed_bill_financing','nci_value_proxy','employee_past_service_claims'])
 p=equity/D(eq['shares_million']);assert abs(p-D(eq['per_share']))<D('1e-25');assert len(cash)==11;assert abs(D(cash[0]['t_years'])-D(49)/365)<D('1e-40')
 for row in cash:assert abs(D(row['original_enterprise_fcff'])-D(row['delta_operating_cash'])-D(row['opening_tax_settlement'])-D(row['dcf_fcff']))<D('1e-25')
 for row in z['core']['annual']:
  revenue=D(row['revenue']);ebit=revenue-sum(D(row[k]) for k in ['cost','sales','admin','rd','surcharge','credit'])
  assert abs(ebit-D(row['core_ebit']))<D('1e-25')
  assert abs(D(row['nopat'])-ebit*(1-D(row['tax_rate'])))<D('1e-25')
  assert abs(D(row['cash_capex'])-D(row['maintenance'])-D(row['project_expansion'])-D(row['nonproject_expansion']))<D('1e-25')
 r36=z['dcf']['transition'][-1];r37,r38=z['dcf']['stable_detail']
 for field in ['revenue','nopat','cash_capex','enterprise_fcff']:
  assert abs(D(r38[field])/D(r37[field])-1-g)<D('1e-25'),(key,field)
 rr=(D(r37['nopat'])-D(r36['nopat']))/(D(r36['net_reinvestment'])+D(cash[-1]['delta_operating_cash']))
 assert abs(rr-D(st['new_return']))<D('1e-25')
 checks[key]={'price':str(p),'explicitPV':str(pv),'terminalPV':str(tv),'operatingValue':str(ev),'equity':str(equity),'stableReturn':str(rr),'year_checks':[2026,2027,2032,2036,2037,2038]}
reverse=original['price_condition'];replayed=m.evaluate(i,i['scenarios']['base'],b,np,D(reverse['root_delta']))
assert abs(replayed['equity_bridge']['per_share']-D('96.20'))<D('1e-9')
checks['price_reverse']={'delta':reverse['root_delta'],'replayed_price':str(replayed['equity_bridge']['per_share']),'revenue2031':str(replayed['core']['annual'][-1]['revenue']),'fees2031':{k:str(replayed['core']['annual'][-1][k]) for k in ['sales','admin','rd']},'fcff2031':str(replayed['valuation_cash']['cash_schedule'][5]['dcf_fcff']),'inside_research_range':False}
(H/'独立数字底稿.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
(H/'敏感性完整路径.json').write_text(json.dumps(allpaths,ensure_ascii=False,indent=2,default=m.enc),encoding='utf8')
with (H/'经济假设候选对照.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
(H/'经济假设候选对照.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False))
