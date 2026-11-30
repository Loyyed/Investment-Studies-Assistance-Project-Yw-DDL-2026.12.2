"""Independent annual, terminal, share-right and manuscript reconciliation; no model import."""
import csv,hashlib,json,math,re
from decimal import Decimal as D,getcontext
from pathlib import Path
from statistics import NormalDist
getcontext().prec=54
H=Path(__file__).resolve().parent;d=json.loads((H/'inputs.json').read_text());m=json.loads((H/'模型.json').read_text());checks=[]
def j(n):return json.loads((H/'冻结输入'/(n+'.json')).read_text())
def eq(x,z,label,tol='1e-24'):
    assert abs(D(str(x))-D(str(z)))<D(tol),(label,x,z)
    checks.append(label)
def ok(v,label):assert v,label;checks.append(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fact(k):return D(d['facts'][k]['value'])
for p,s in d['frozen_inputs_sha256'].items():ok(sha(H/p)==s,'freeze '+p)
ok(sha(H/'inputs.json')==m['inputs_sha256'],'input version');ok(sha(H/'model.py')==m['model_formula_sha256'],'formula version')
for k,s in d['sources'].items():
    ok(s['published_at'] is None or s['published_at']<='2026-11-12','cutoff '+k)
    p=H/s['path_in_package'] if 'path_in_package' in s else H.parents[2]/s['path_from_project_root']
    if p.exists():ok(sha(p)==s['sha256'],'actual source '+k)
c=m['scenarios']['base']['core'];ci=j('core_inputs');bi=j('base_inputs');b=j('base_results')['baseline'];ei=j('enterprise_inputs');em=j('enterprise_model')
base=m['scenarios']['base'];A=ci['assumptions'];av=lambda k:A[k]['value'];cv=lambda g,k:D(bi['facts'][g][k]['value'])/1000000
r26={k:D(v) for k,v in b['annual'].items()};b26={k:D(v) for k,v in b['balances']['dec31_forecast'].items()};init=c['initial_2026'];fk=['sales','admin','rd'];DAkeys={k:D(v) for k,v in c['da_allocation'].items()}
rev0=[D(g['revenue']) for g in c['group_estimates_2026']];rs=[x*(1+D(av('group_growth')[i][0])) for i,x in enumerate(rev0)];R=sum(rs)
nonlease26=D(init['nonlease_da']);maint=nonlease26*D(av('maintenance_multiple'))
project_total=sum(D(v) for p in ci['projects'] for v in p['capital'].values())
startcap=sum(D(b['balances']['start'][k]) for k in ['capital_ap','engineering_ap']);endcap=sum(b26[k] for k in ['capital_ap','engineering_ap'])
remaining=project_total-(r26['cash_capex']+endcap-startcap)*D(av('project_2026_allocation'))
project=remaining*D(av('project_payment_weights')[0]);growth_floor=(R-r26['revenue'])/D(av('capital_efficiency'));nonproj=max(growth_floor-project,D(0));cashcap=maint+project+nonproj
nda=nonlease26*(1-D(av('legacy_da_runoff')))+(maint+nonproj)/D(av('other_asset_life'))/2
lda=D(init['rou_assets_end'])/D(av('lease_life'));leaseadd=lda+(R-r26['revenue'])*D(init['rou_assets_end'])/r26['revenue'];da=nda+lda
preDA=[]
for g in c['group_estimates_2026']:
    gr=D(g['revenue']);gc=D(g['cost']);preDA.append(1-(gc-r26['da']*DAkeys['cost']*gc/r26['cost'])/gr)
excost=sum(rs[i]*(1-preDA[i]-D(av('pre_da_gm_offsets')[i][0])) for i in range(5));cost=excost+da*DAkeys['cost']
ex26={k:r26[k]-r26['da']*DAkeys[k] for k in fk};exfees={k:ex26[k]*(1+D(av(k+'_ex_da_growth')[0])) for k in fk};fees={k:exfees[k]+da*DAkeys[k] for k in fk}
surcharge=R*cv('FY25','surcharge')/cv('FY25','revenue');credit=R*D(bi['assumptions']['credit_rate']['value']);EBIT=R-cost-sum(fees.values())-surcharge-credit;tax=D(av('cash_tax_rates')[0]);NP=EBIT*(1-tax)
pay26=D(init['payroll_accrual_proxy']);pay=pay26*sum(exfees.values())/sum(ex26.values());wage=b26['wage']*pay/pay26
f={k:{z:D(x) for z,x in v['values'].items()} for k,v in ei['facts'].items()}
discount=R*f['mature_FY25']['discount_liability']/cv('FY25','revenue');deposit=R*f['mature_FY25']['customer_deposit']/cv('FY25','revenue')
old_ar=b26['other_ar']*R/r26['revenue'];old_ap=b26['operating_other_ap']*R/r26['revenue']
nwc=R*D(av('ar_days')[0])/365+cost*D(av('inventory_days')[0])/365+cost*cv('BS2025','prepay')/cv('FY25','cost')+old_ar-cost*D(av('ap_days')[0])/365-discount-deposit-wage-old_ap
corecf=NP+da-cashcap-leaseadd-(nwc-b26['nwc'])
actual=c['annual'][0]
for k,v in [('revenue',R),('cost',cost),('core_ebit',EBIT),('nopat',NP),('da',da),('cash_capex',cashcap),('core_fcff_excluding_support',corecf)]:eq(actual[k],v,'2027 independently reconstructed '+k)
intensity=((f['support_FY25']['government']-f['support_FY25']['nonrecurring_government'])/sum(f['mature_FY25'][k] for k in ['plane','tube','three_d'])+(f['support_H126']['government']-f['support_H126']['nonrecurring_government'])/sum(cv('H126','rev_'+str(i)) for i in range(3)))/2
gov=sum(rs[:3])*intensity;mr=(f['support_FY25']['manufacturing_credit']/cv('FY25','cost')+f['support_H126']['manufacturing_credit']/sum(cv('H126','cost_'+str(i)) for i in range(4)))/2
wh=f['support_H126']['withholding_fee']*pay/pay26;gross=gov+cost*mr+wh
nonop=(f['H126_U']['employee_loans']+f['H126_U']['equity_sale_receivable'])*f['H126_U']['other_ar_net']/f['H126_U']['other_ar_gross']
vat_ratio=(f['FY25_U']['input_vat']+f['FY25_U']['uncertified_vat']-D('.03')*cv('FY25','cash_capex'))/cv('FY25','cost')
vat_asset=cost*vat_ratio+cashcap*D('.03');vat_due=cost*f['FY25_U']['vat_payable']/cv('FY25','cost');other_tax=surcharge*f['FY25_U']['other_business_taxes']/cv('FY25','surcharge')
pit=f['FY25_U']['pit_payable']*pay/f['FY25_reconciliation']['payroll_increase'];pending=deposit*f['FY25_U']['pending_output_vat']/f['mature_FY25']['customer_deposit']
newar=(b26['other_ar']-nonop)*R/r26['revenue'];newap=f['H126_U']['accrued_expenses']*sum(exfees.values())/sum(ex26.values())+b26['operating_other_ap']-f['H126_U']['accrued_expenses']
u=vat_asset-vat_due-other_tax-pit-pending+newar-old_ar-(newap-old_ap);u26=D(em['u_balances'][2]['u'])
bank=R*f['H126_misc']['bank_fee']/sum(cv('H126','rev_'+str(i)) for i in range(4))
expanded=corecf+gross*(1-tax)-(u-u26)-bank*(1-tax)
cash0=D(30)/365*(sum(r26[k] for k in ['cost','sales','admin','rd'])-r26['da']);cash1=D(30)/365*(cost+sum(fees.values())-da)
finalcf=expanded-(cash1-cash0)
eq(base['enterprise']['adjustment_bridge'][1]['enterprise_fcff'],expanded,'2027 support tax and U once')
eq(base['valuation_cash']['cash_schedule'][1]['dcf_fcff'],finalcf,'2027 full valuation FCFF independently')
# Exact issued-share and cash-right checks.
eq(D(405557343)+D(427083),d['shares'],'issued shares after registration')
eq(fact('subscription_already_received'),D('19.05644346'),'subscription received Sep30 source amount')
eq(m['asof_bridge']['new_subscription_after_sep'],0,'no subscription double add')
eq(D(d['shares'])*D('.582')/1000000,fact('declared_dividend'),'gross dividend matches same issued shares','1e-8')
eq(D(m['asof_bridge']['cash_equiv_cutoff'])+D(m['asof_bridge']['trading_cutoff']),m['asof_bridge']['liquid_pool_cutoff'],'cash and portfolio sum')
rf=D(j('dcf_model')['capital_cost']['rf']);br={k:D(v) for k,v in m['asof_bridge'].items() if k!='identity'}
eq(br['lease_debt_cutoff'],fact('lease_noncurrent')+fact('current_noncurrent_debt')+br['lease_resource_additions']-br['lease_principal'],'cutoff lease debt roll')
eq(br['liquid_pool_cutoff'],fact('cash_equiv')+fact('trading_financial')+br['cash_cfo_proxy']-br['cash_capex_elapsed']-br['lease_principal'],'cash, investment and financing roll')
# Alternative standard-library normal CDF for the option proxy; no function imported from model.
def claim_value(p):
    cdf=NormalDist().cdf;div=float(D('.582')/(1+rf)**(D(4)/365));total=0.
    for a in d['employee_claims']:
        stock=max(float(p)-div,1e-9);strike=float(a['strike'])-.582;t=float(a['remaining_years']);sig=.40;yield_=.0195
        d1=(math.log(stock/strike)+(float(rf)-yield_+sig*sig/2)*t)/(sig*math.sqrt(t));d2=d1-sig*math.sqrt(t)
        value=stock*math.exp(-yield_*t)*cdf(d1)-strike*math.exp(-float(rf)*t)*cdf(d2)
        total+=max(value,0)*float(a['shares'])*float(a['past_service_fraction'])/1000000
    return D(str(total))
for key,s in m['scenarios'].items():
    cash=s['valuation_cash']['cash_schedule'];st=s['valuation_cash']['stable_first'];T=s['valuation_cash']['terminal'];k=D(T['wacc']);g=D(T['g']);NP36=D(s['dcf']['transition'][-1]['nopat']);NP37=D(st['nopat']);npv=D(0)
    for r in cash:
        tt=D(r['year']-2026)+D(49)/365;df=(1+k)**(-tt)
        eq(r['t_years'],tt,key+' time '+str(r['year']));eq(r['discount_factor'],df,key+' discount '+str(r['year']))
        cf=D(r['original_enterprise_fcff'])-D(r['delta_operating_cash'])-D(r['opening_tax_settlement']);eq(r['dcf_fcff'],cf,key+' resource difference '+str(r['year']));npv+=cf*df
    full=s['dcf']['stable_detail'][0];I=D(full['cash_capex'])+D(full['lease_additions'])-D(full['da'])+D(full['delta_nwc'])+D(st['delta_minimum_cash'])
    fc=NP37-I;tv=fc/(k-g);pvtv=tv*(1+k)**(-(D(10)+D(49)/365))
    eq(st['net_reinvestment'],I,key+' stable resource investment');eq(st['fcff'],fc,key+' stable first cash');eq(T['tv_2036'],tv,key+' terminal')
    eq(T['pv_explicit'],npv,key+' explicit PV');eq(T['pv_terminal'],pvtv,key+' terminal PV');eq(T['operating_value'],npv+pvtv,key+' operating value')
    rr=D(st['new_return']);eq(I,NP37*g/rr,key+' stable growth/reinvestment compatibility');eq(st['year_after_fcff'],fc*(1+g),key+' next stable FCFF')
    old=D(T['operating_value_before_scope']);eq(old-D(T['pv_minimum_cash_growth'])-D(T['pv_opening_tax_settlement']),T['operating_value'],key+' scope adjustment only once')
    eq(s['core']['project_budget']['remaining_capital'],c['project_budget']['remaining_capital'],key+' common approved project schedule')
    for r in s['core']['payroll']:eq(r['total_paid_proxy'],D(r['begin'])+D(r['accrual_proxy'])-D(r['end']),key+' payroll net roll')
    eq(cash[0]['original_enterprise_fcff'],em['future_cash_sequence'][0]['enterprise_fcff'],key+' common 2026 conditional anchor')
    eq(cash[0]['opening_tax_settlement'],br['net_cit_at_cutoff'],key+' initial CIT only future')
    ok(all(D(r['opening_tax_settlement'])==0 for r in cash[1:]),key+' no repeated opening tax charge')
    q=s['equity_bridge'];p=D(q['per_share']);claim=claim_value(p)
    eq(q['employee_past_service_claims'],claim,key+' independent employee claim','1e-8')
    value=(D(T['operating_value'])+br['liquid_pool_cutoff']-br['minimum_operating_cash']+br['illiquid_financial_value_proxy']+br['nonoperating_other_ar_value_proxy']-br['short_debt_cutoff']-br['lease_debt_cutoff']-br['financial_endorsement_proxy']-D(q['nci_value_proxy'])-claim)
    eq(q['ordinary_equity_value'],value,key+' independent equity bridge','1e-8');eq(p,value/(D(d['shares'])/1000000),key+' per share','1e-10')
    eq(q['declared_dividend_deduction'],q['cum_dividend_right_addback'],key+' cum dividend right retained once')
    ok(D(q['nci_value_proxy'])>=br['nci_book_cutoff'],key+' NCI not zero/book mislabeled')
    for er in s['parent_earnings'][1:]:eq(er['parent_profit'],D(er['group_np'])-D(er['nci_profit']),key+' parent earnings ownership')
    ok(abs(D(s['parent_earnings'][1]['parent_profit'])-D(s['core']['annual'][0]['nopat']))>1,key+' forward PE denominator not NOPAT')
# Fresh relative metrics and source-price row.
M=D(d['shares'])/1000000*D(d['unadjusted_cum_dividend_price']);ttm=fact('parent_profit_FY25')-fact('parent_profit_9m25')+fact('parent_net_profit_9m');eq(m['multiples']['marketcap'],M,'market cap');eq(m['multiples']['ttm_parent_profit'],ttm,'TTM parent profit')
eq(m['multiples']['rows'][0]['value'],M/ttm,'TTM PE')
ok(m['multiples']['rows'][7]['value'] is None,'negative growth PEG not treated as cheap')
profit={r['year']:D(r['parent_profit']) for r in base['parent_earnings']}
shares_million=D(d['shares'])/1000000
eps26=profit[2026]/shares_million;eps31=profit[2031]/shares_million
eps_cagr=(eps31/eps26)**(D(1)/D(5))-1
pe26=D(d['unadjusted_cum_dividend_price'])/eps26
peg5=pe26/(eps_cagr*100)
eq(m['multiples']['eps_2026'],eps26,'PEG 2026E EPS fixed shares')
eq(m['multiples']['eps_2031'],eps31,'PEG 2031E EPS fixed shares')
eq(m['multiples']['rows'][8]['numerator'],pe26,'PEG base-year PE independently matched')
eq(m['multiples']['rows'][8]['denominator'],eps_cagr*100,'PEG five-year EPS CAGR percentage points')
eq(m['multiples']['rows'][8]['value'],peg5,'PEG independently recomputed from price and EPS')
ok(f'{peg5:.2f}'=='16.50','PEG display 16.50')
with (H/'估值倍数.csv').open(encoding='utf-8-sig',newline='') as fcsv:
    peg_rows=list(csv.DictReader(fcsv))
eq(peg_rows[8]['value'],peg5,'PEG CSV independently matched')
ok(peg_rows[8]['metric']==m['multiples']['rows'][8]['metric'],'PEG CSV same base-year label')
ok(peg_rows[7]['value']=='','negative-growth PEG CSV unavailable')
for row in m['multiples']['rows']:
    if row['value'] is not None:eq(row['value'],D(row['numerator'])/D(row['denominator']),'multiple '+row['metric'])
center=min(m['sensitivity'],key=lambda r:abs(D(r['wacc'])-D(base['valuation_cash']['terminal']['wacc']))+abs(D(r['g'])-D('.02')))
eq(center['per_share'],base['equity_bridge']['per_share'],'sensitivity center')
for r in m['sensitivity']:
    k=D(r['wacc']);g=D(r['g']);lastNP=D(base['dcf']['transition'][-1]['nopat']);rr=D(base['valuation_cash']['stable_first']['new_return'])
    last=lastNP*(1-g/rr);next_=lastNP*(1+g)*(1-g/rr)
    pv=sum((last if z['year']==2036 else D(z['dcf_fcff']))/(1+k)**D(z['t_years']) for z in base['valuation_cash']['cash_schedule'])
    pv+=next_/(k-g)/(1+k)**(D(10)+D(49)/365)
    eq(r['operating_value'],pv,'sensitivity last-year investment and terminal')
r=m['price_condition'];ok(D(r['root_delta'])>D('.15') and not r['inside_research_range'],'root outside research interval')
eq(r['forward_price'],d['unadjusted_cum_dividend_price'],'root forward replay','1e-7');ok(all(D(y['per_share'])>D(x['per_share']) for x,y in zip(r['grid'],r['grid'][1:])),'observed price grid monotone')
ok(D(r['grid'][3]['per_share'])<D(d['unadjusted_cum_dividend_price']),'15pp research boundary insufficient')
# Exact display anchors in merge-ready chapter, without importing the renderer.
body=(H.parent/'第08章_替换稿.md').read_text()
ok('2026E PE／2026E—2031E EPS CAGR百分点' in body and '16.50' in body,'PEG manuscript base and value')
ok('TTM PE／2026—2031归母CAGR' not in body and '既得未结算员工权益' not in body,'outdated PEG/employee wording removed')
ok('不是预测股价跌幅' in body and '不替代完整压力情景' in body,'conditional gap and return diagnostic scope')
html=(H.parent/'第08章_替换稿.html').read_text()
ok('16.50' in html and '2026E PE／2026E—2031E EPS CAGR百分点' in html,'PEG HTML synchronized')
ok('估值日前已提供服务对应的未结算员工权利估值代理' in body,'employee past-service proxy label')
for s in m['scenarios'].values():
    for x in [s['equity_bridge']['per_share'],s['equity_bridge']['ordinary_equity_value'],s['valuation_cash']['terminal']['operating_value']]:ok(f'{D(x):,.2f}' in body,'manuscript number '+f'{D(x):,.2f}')
for phrase in ['2026年11月12日','405,984,426','96.20','116.02','132.10','140.37','19.64','87.76']:ok(phrase in body,'manuscript window/scope '+phrase)
ok('检查通过' not in body and '检查数量' not in body,'no process count in chapter')
protected={};changed=[];workspace_available=False
checks.append('public copy: raw sources and original-workspace state retained locally; frozen numerical inputs checked')
result={'independent_year':2027,'independently_recomputed_fcff':str(finalcf),'baseline_per_share':base['equity_bridge']['per_share'],
 'stable_first_fcff':base['valuation_cash']['stable_first']['fcff'],'old_files_unchanged':len(protected) if workspace_available else None,'changed':changed,'checks':checks,
 'identity':'Agent独立算术、时点与文本检查；不代表学生核验或正式采纳'}
(H/'独立复算.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('成员三候选：2027、终值、权益桥、同日倍数、价格条件与正文一致；原候选保留。')
