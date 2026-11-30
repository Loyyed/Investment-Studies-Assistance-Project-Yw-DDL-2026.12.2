"""Complete member-three candidate, using frozen inputs and isolated formula copies."""
import copy, csv, hashlib, importlib.util, json, math
from decimal import Decimal as D,getcontext
from pathlib import Path
H=Path(__file__).resolve().parent

def read(p):return json.loads(p.read_text())
def frozen(k):return read(H/'冻结输入'/(k+'.json'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x):
    if isinstance(x,D):return str(x)
    raise TypeError(type(x))
def write(n,x):(H/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=enc)+'\n')
def table(n,rows):
    if not rows:return
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (H/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
def module(k):
    s=importlib.util.spec_from_file_location('member3_'+k,H/'公式'/k/'build.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=module('core');E=module('enterprise');V=module('dcf')
getcontext().prec=44

def confirm_inputs(inp):
    for p,s in inp['frozen_inputs_sha256'].items():assert sha(H/p)==s,('冻结数字或公式变化须明确另版',p)
    for k,s in inp['sources'].items():
        assert s['published_at'] is None or s['published_at']<='2026-11-12'
        if 'path_in_package' in s:assert sha(H/s['path_in_package'])==s['sha256'],k

def money(inp,k):return D(inp['facts'][k]['value'])
def assumptions(inp):return {k:v['value'] for k,v in inp['bridge_assumptions'].items()}

def core_for(case,delta=D(0),elasticity=D('.8')):
    ci=frozen('core_inputs');bi=frozen('base_inputs');base=frozen('base_results')['baseline']
    for k,val in case.get('core_overrides',{}).items():
        ci['assumptions'][k]['value']=copy.deepcopy(val)
        ci['assumptions'][k]['reason']='本情景：'+case['story']+'；原基准理由只作比较：'+ci['assumptions'][k].get('reason','')
    if 'gm_extra' in case:
        for j,extra in enumerate(case['gm_extra']):
            ci['assumptions']['pre_da_gm_offsets']['value'][j]=[str(D(x)+D(extra)) for x in ci['assumptions']['pre_da_gm_offsets']['value'][j]]
    if delta:
        oldci=frozen('core_inputs');init=frozen('core_model')['group_estimates_2026']
        base_rev=[D(x['revenue']) for x in init];trial_rev=base_rev.copy();prev_scale=D(1)
        for t in range(5):
            for j in range(5):
                bg=D(oldci['assumptions']['group_growth']['value'][j][t]);base_rev[j]*=1+bg
                ci['assumptions']['group_growth']['value'][j][t]=str(bg+delta);trial_rev[j]*=1+bg+delta
            scale=(sum(trial_rev)/sum(base_rev))**elasticity
            for key in ['sales_ex_da_growth','admin_ex_da_growth','rd_ex_da_growth']:
                ci['assumptions'][key]['value'][t]=str((1+D(oldci['assumptions'][key]['value'][t]))*scale/prev_scale-1)
            prev_scale=scale
    getcontext().prec=42;c=B.calculate(ci,bi,base);getcontext().prec=44
    return c,ci

def enterprise_for(c,case):
    ei=frozen('enterprise_inputs');facts={k:{j:D(str(x)) for j,x in v['values'].items()} for k,v in ei['facts'].items()}
    e=E.calculate(ei,c,frozen('base_results')['baseline'],frozen('base_inputs'),facts)
    intensity=D(e['parameters']['recurring_intensity_base']);mult=D(case['support_multiplier']);days=D(case['support_days'])
    e['parameters']['historical_recurring_intensity']=intensity
    e['parameters']['recurring_intensity_base']=intensity*mult
    prev_ar=D(0)
    for index,row in enumerate(e['adjustment_bridge']):
        if row['year']==2026:
            row['support_receivable_end']=D(0);row['support_receivable_days']=D(0);continue
        tax=D(c['annual'][index-1]['tax_rate']);gov=D(row['gross_recurring_government'])*mult
        gross=gov+D(row['manufacturing_credit'])+D(row['withholding_fee']);ar=gov*days/365
        row.update(gross_recurring_government=gov,gross_support=gross,support_cash_tax=gross*tax,
          support_receivable_change=ar-prev_ar,support_net_cash=gross*(1-tax)-(ar-prev_ar),support_receivable_end=ar,support_receivable_days=days)
        row['enterprise_fcff']=D(row['original_core_fcff'])+row['support_net_cash']-D(row['delta_u'])+D(row['other_necessary_adjustment']);prev_ar=ar
    e['future_cash_sequence']=[{'year':r['year'],'period':r['period'],'enterprise_fcff':r['enterprise_fcff']} for r in e['adjustment_bridge']]
    return e

def dcf_for(c,e,case,delta=D(0)):
    di=frozen('dcf_inputs')
    for k,x in case.get('dcf_overrides',{}).items():
        di['assumptions'][k]['value']=copy.deepcopy(x)
        di['assumptions'][k]['reason']='本情景：'+case['story']+'；原基准理由只作比较：'+di['assumptions'][k].get('reason','')
    if delta:
        for j in range(5):
            for t,factor in enumerate(['.6','.3','.1','0','0']):
                di['assumptions']['group_growth']['value'][j][t]=str(D(di['assumptions']['group_growth']['value'][j][t])+delta*D(factor))
    return V.calculate(di,c,e,frozen('enterprise_inputs')),di

def asof_bridge(inp):
    a=assumptions(inp);base=frozen('base_results')['baseline'];em=frozen('enterprise_model');bm=frozen('core_model')
    pre={k:D(v) for k,v in base['elapsed_estimate'].items()};annual={k:D(v) for k,v in base['annual'].items()}
    sep,cut=em['u_balances'][:2];sup=em['support_schedule'][0]
    support_net=D(sup['net_support_cash'])*D(43)/92
    bank=D(pre['revenue'])*D(em['parameters']['bank_fee_revenue_ratio'])*(1-D('.13'))
    economic_pre_fcff=pre['fcff']+support_net-(D(cut['u'])-D(sep['u']))-bank
    unlevered_cash_ops=economic_pre_fcff+pre['cash_capex']+pre['lease_investment']
    sbc=money(inp,'sbc_FY25')/money(inp,'fees_FY25')*sum(pre[k] for k in ['sales','admin','rd'])
    pool0=money(inp,'cash_equiv')+money(inp,'trading_financial');receipt=pool0*D(a['cash_portfolio_yield'])*D(43)/365
    kd=D(frozen('dcf_model')['capital_cost']['debt_cost']);ftax=D(a['financial_income_tax'])
    debt=money(inp,'short_debt');lease0=money(inp,'lease_noncurrent')+money(inp,'current_noncurrent_debt')
    principal=(money(inp,'lease_cash_H126')-money(inp,'lease_interest_H126'))*D(43)/181
    lease_interest=lease0*kd*D(43)/365;debt_interest=debt*kd*D(43)/365
    cash_cfo=unlevered_cash_ops+sbc+receipt*(1-ftax)-debt_interest*(1-ftax)-lease_interest*(1-ftax)
    pool_delta=cash_cfo-pre['cash_capex']-principal
    pool=pool0+pool_delta;cash=pool-money(inp,'trading_financial')
    lease=lease0+pre['lease_investment']-principal
    operating_cash=D(a['minimum_cash_days'])/365*(sum(annual[k] for k in ['cost','sales','admin','rd'])-annual['da'])
    endorse=money(inp,'other_current_liabilities')-D(sep['pending_output_vat'])
    residual_cit=money(inp,'taxes_total')-sum(D(sep[k]) for k in ['vat_payable','other_business_taxes','normal_payroll_tax'])
    net_cit=max(residual_cit-money(inp,'prepaid_tax_H126'),D(0))
    other_ar=D(em['parameters']['nonoperating_other_ar_proxy'])*D(a['employee_loan_recovery'])
    illiquid=sum(money(inp,k) for k in ['long_equity','other_equity','other_noncurrent_financial'])*D(a['illiquid_financial_recovery'])
    nci_book=money(inp,'nci_book')+money(inp,'nci_profit_9m')*D(43)/273
    return dict(cash_sep=money(inp,'cash'),restricted_cash=money(inp,'cash')-money(inp,'cash_equiv'),
      cash_equiv_sep=money(inp,'cash_equiv'),trading_sep=money(inp,'trading_financial'),liquid_pool_sep=pool0,
      core_economic_fcff_elapsed=pre['fcff'],expanded_economic_fcff_elapsed=economic_pre_fcff,
      operating_cash_before_capital=unlevered_cash_ops,sbc_non_cash_proxy=sbc,
      portfolio_receipts=receipt,portfolio_cash_tax=receipt*ftax,debt_interest=debt_interest,lease_interest=lease_interest,
      cash_cfo_proxy=cash_cfo,cash_capex_elapsed=pre['cash_capex'],lease_principal=principal,lease_resource_additions=pre['lease_investment'],
      new_subscription_after_sep=D(0),dividend_paid_before_cutoff=D(0),net_loan_change=D(0),external_financial_purchase_after_sep=D(0),unrealized_revaluation_after_sep=D(0),fx_after_sep=D(0),
      liquid_pool_change=pool_delta,liquid_pool_cutoff=pool,cash_equiv_cutoff=cash,trading_cutoff=money(inp,'trading_financial'),
      minimum_operating_cash=operating_cash,short_debt_cutoff=debt,lease_debt_cutoff=lease,financial_endorsement_proxy=endorse,
      net_cit_at_cutoff=net_cit,estimated_gross_cit=residual_cit,prepaid_cit=money(inp,'prepaid_tax_H126'),
      illiquid_financial_value_proxy=illiquid,nonoperating_other_ar_value_proxy=other_ar,nci_book_cutoff=nci_book,
      dividend_payable_sep=money(inp,'dividend_payable_sep'),dividend_payable_cutoff=money(inp,'declared_dividend'),
      dividend_increment=money(inp,'declared_dividend')-money(inp,'dividend_payable_sep'),
      identity='9月底披露＋前43天条件现金滚动；未披露交易及市值变化按明确不变条件，非11月12日实绩')

def add_operating_cash(dcf,c,bridge,days):
    initial=bridge['minimum_operating_cash'];previous=initial;cash=[];end_reserves={2026:initial}
    operating={r['year']:r for r in c['annual']};operating.update({r['year']:r for r in dcf['transition']+dcf['stable_detail']})
    for source in dcf['discount_schedule']:
        year=source['year']
        if year==2026:reserve=initial
        else:
            rr=operating[year];reserve=days/365*(sum(D(rr[k]) for k in ['cost','sales','admin','rd'])-D(rr['da']))
        delta=reserve-previous;taxsettle=bridge['net_cit_at_cutoff'] if year==2026 else D(0)
        cf=D(source['fcff'])-delta-taxsettle
        cash.append(dict(year=year,original_enterprise_fcff=D(source['fcff']),cash_reserve_begin=previous,cash_reserve_end=reserve,
          delta_operating_cash=delta,opening_tax_settlement=taxsettle,dcf_fcff=cf,t_years=D(source['t_years']),
          discount_factor=D(source['discount_factor']),pv=cf*D(source['discount_factor'])))
        previous=reserve;end_reserves[year]=reserve
    r37,r38=dcf['stable_detail'];reserve37=days/365*(sum(D(r37[k]) for k in ['cost','sales','admin','rd'])-D(r37['da']))
    reserve38=days/365*(sum(D(r38[k]) for k in ['cost','sales','admin','rd'])-D(r38['da']))
    dn37=reserve37-previous;np37=D(r37['nopat']);g=D(dcf['terminal']['g']);wacc=D(dcf['capital_cost']['wacc'])
    i36=D(dcf['terminal']['last_explicit_reinvestment'])+cash[-1]['delta_operating_cash']
    i37=D(dcf['terminal']['net_reinvestment_next'])+dn37
    return37=(np37-D(dcf['transition'][-1]['nopat']))/i36
    first=np37-i37;tv=first/(wacc-g);pv_exp=sum(r['pv'] for r in cash);pv_tv=tv*cash[-1]['discount_factor']
    original=D(dcf['terminal']['operating_asset_value']);value=pv_exp+pv_tv
    return dict(cash_schedule=cash,stable_first=dict(year=2037,nopat=np37,minimum_cash_end=reserve37,delta_minimum_cash=dn37,
       net_reinvestment=i37,fcff=first,new_return=return37,reinvestment_rate=i37/np37,
       year_after_fcff=D(r38['enterprise_fcff'])-(reserve38-reserve37)),
       terminal=dict(wacc=wacc,g=g,tv_2036=tv,pv_explicit=pv_exp,pv_terminal=pv_tv,terminal_share=pv_tv/value,
        operating_value_before_scope=original,pv_minimum_cash_growth=sum(x['delta_operating_cash']*x['discount_factor'] for x in cash)+dn37/(wacc-g)*cash[-1]['discount_factor'],
        pv_opening_tax_settlement=sum(x['opening_tax_settlement']*x['discount_factor'] for x in cash),operating_value=value))

def normal_cdf(x):return .5*(1+math.erf(x/math.sqrt(2)))
def option(s,k,t,rf,vol,q):
    if s<=0:return 0.
    d1=(math.log(s/k)+(rf-q+.5*vol*vol)*t)/(vol*math.sqrt(t));d2=d1-vol*math.sqrt(t)
    return s*math.exp(-q*t)*normal_cdf(d1)-k*math.exp(-rf*t)*normal_cdf(d2)

def employee_claims(inp,p,rf):
    a=assumptions(inp);div=D('.582')/(1+rf)**(D(4)/365);total=D(0);details=[]
    for claim in inp['employee_claims']:
        val=option(max(float(p-div),1e-9),float(D(claim['strike'])-D('.582')),float(claim['remaining_years']),float(rf),float(a['employee_volatility']),float(a['employee_dividend_yield']))
        value=D(str(max(val,0)))*D(claim['shares'])*D(claim['past_service_fraction'])/1000000
        details.append(dict(plan=claim['plan'],count=D(claim['shares']),strike=D(claim['strike']),past_service_fraction=D(claim['past_service_fraction']),value_proxy=value));total+=value
    return total,details

def operating_nopat_2027(c,e):
    r=c['annual'][0];er=e['adjustment_bridge'][1];t=D(r['tax_rate'])
    return D(r['nopat'])+(D(er['gross_support'])-D(er['bank_fee']))*(1-t)

def equity(inp,adjusted,c,e,bridge,base_nopat):
    cc=frozen('dcf_model')['capital_cost'];ke=D(cc['cost_of_equity']);rf=D(cc['rf']);shares=D(inp['shares'])/1000000
    current_nci_income=money(inp,'nci_profit_9m')*365/273
    nci=max(bridge['nci_book_cutoff'],current_nci_income/ke*operating_nopat_2027(c,e)/base_nopat)
    preemployee=(adjusted['terminal']['operating_value']+bridge['liquid_pool_cutoff']-bridge['minimum_operating_cash']+
      bridge['illiquid_financial_value_proxy']+bridge['nonoperating_other_ar_value_proxy']-
      bridge['short_debt_cutoff']-bridge['lease_debt_cutoff']-bridge['financial_endorsement_proxy']-nci)
    low,high=D(0),max(preemployee/shares,D(1))
    for _ in range(90):
        mid=(low+high)/2;claim,_=employee_claims(inp,mid,rf)
        if mid*shares+claim>preemployee:high=mid
        else:low=mid
    p=(low+high)/2;claims,details=employee_claims(inp,p,rf);value=preemployee-claims
    dividend=money(inp,'declared_dividend')/(1+rf)**(D(4)/365)
    return dict(operating_value=adjusted['terminal']['operating_value'],excess_liquid_assets=bridge['liquid_pool_cutoff']-bridge['minimum_operating_cash'],
      illiquid_financial_assets=bridge['illiquid_financial_value_proxy'],financial_other_receivable=bridge['nonoperating_other_ar_value_proxy'],
      short_debt=bridge['short_debt_cutoff'],lease_debt=bridge['lease_debt_cutoff'],endorsed_bill_financing=bridge['financial_endorsement_proxy'],
      nci_value_proxy=nci,employee_past_service_claims=claims,employee_details=details,
      declared_dividend_deduction=dividend,cum_dividend_right_addback=dividend,
      ordinary_equity_value=value,shares_million=shares,per_share=value/shares,ex_dividend_equivalent=(value-dividend)/shares,
      market_price=D(inp['unadjusted_cum_dividend_price']),difference_per_share=value/shares-D(inp['unadjusted_cum_dividend_price']),relative_gap=value/shares/D(inp['unadjusted_cum_dividend_price'])-1,
      identity='含权普通股价值；少数及员工权利为估值代理，非已核实交易公允价值')

def forecast_earnings(inp,c,e,dcf,bridge):
    a=assumptions(inp);fee=D(a['cash_portfolio_yield']);itax=D(a['financial_income_tax']);ke=D(frozen('dcf_model')['capital_cost']['debt_cost'])
    frac=money(inp,'nci_profit_9m')/money(inp,'net_profit_9m');financial=bridge['liquid_pool_cutoff']*fee
    # Only the currently held financial portfolio. No earnings on future accumulated FCFF or forecast fair-value gains.
    debt_interest=(bridge['short_debt_cutoff']+bridge['lease_debt_cutoff'])*ke
    base=frozen('base_results')['baseline'];q4=base['q4'];sup=e['support_schedule'][0]
    q4_pbt=D(q4['core_ebit'])+D(sup['gross_support'])-D(q4['revenue'])*D(e['parameters']['bank_fee_revenue_ratio'])
    q4_fin=financial*D(92)/365;q4_interest=debt_interest*D(92)/365
    q4_group_np=q4_pbt*(1-D('.13'))+(q4_fin-q4_interest)*(1-itax);q4_parent=q4_group_np*(1-frac)
    annual26=money(inp,'parent_net_profit_9m')+q4_parent
    rows=[dict(year=2026,operating_profit_q4=q4_pbt,financial_income=q4_fin,financing_interest=q4_interest,
      group_np_q4=q4_group_np,nci_profit_q4=q4_group_np*frac,parent_profit=annual26,identity='前三季归母实绩＋Q4归母预测，不是NOPAT直接代替归母利润')]
    for i,r in enumerate(c['annual']):
        er=e['adjustment_bridge'][i+1];tx=D(r['tax_rate']);op_pbt=D(r['core_ebit'])+D(er['gross_support'])-D(er['bank_fee'])
        group=op_pbt*(1-tx)+(financial-debt_interest)*(1-itax)
        rows.append(dict(year=r['year'],core_ebit=D(r['core_ebit']),gross_operating_support=D(er['gross_support']),
          operating_tax_expense_proxy=op_pbt*tx,financial_income=financial,financing_interest=debt_interest,
          group_np=group,nci_profit=group*frac,parent_profit=group*(1-frac),
          identity='预测所得税费用近似现金税率；金融收益单列、FV上涨和一次补助不预测；少数损益份额代理'))
    elapsed_parent=q4_parent*D(43)/92
    sbc=bridge['sbc_non_cash_proxy'];parent_sbc=sbc*(1-frac)
    book=money(inp,'parent_book')+elapsed_parent+parent_sbc-bridge['dividend_increment']
    return rows,dict(parent_book_cutoff=book,elapsed_parent_profit=elapsed_parent,parent_sbc_capital_proxy=parent_sbc,
      dividend_increment=bridge['dividend_increment'],identity='未披露43天归母净资产滚动；未设OCI新涨或新认购款')

def evaluate(inp,case,bridge,base_nopat,delta=D(0)):
    c,ci=core_for(case,delta,D(inp['reverse_test']['expense_revenue_elasticity']));e=enterprise_for(c,case);dcf,di=dcf_for(c,e,case,delta)
    adj=add_operating_cash(dcf,c,bridge,D(assumptions(inp)['minimum_cash_days']));eq=equity(inp,adj,c,e,bridge,base_nopat)
    earnings,book=forecast_earnings(inp,c,e,dcf,bridge)
    return dict(label=case['label'],story=case['story'],core=c,enterprise=e,dcf=dcf,valuation_cash=adj,equity_bridge=eq,
      parent_earnings=earnings,book_roll=book,adopted_core_assumptions=ci['assumptions'],adopted_dcf_assumptions=di['assumptions'])

def multiples(inp,base,bridge):
    f=lambda k:money(inp,k);eq=base['equity_bridge'];earn={r['year']:D(r['parent_profit']) for r in base['parent_earnings']}
    marketcap=D(inp['shares'])/1000000*D(inp['unadjusted_cum_dividend_price'])
    ttm_np=f('parent_profit_FY25')-f('parent_profit_9m25')+f('parent_net_profit_9m')
    ttm_rev=f('revenue_FY25')-f('revenue_9m25')+f('revenue_9m')
    bi=frozen('base_inputs');num=lambda g,k:D(bi['facts'][g][k]['value'])/1000000
    core9m25=num('Q325','revenue')-sum(num('Q325',k) for k in ['cost','sales','admin','rd','surcharge'])+f('credit_signed_9m25')
    core25=num('FY25','revenue')-sum(num('FY25',k) for k in ['cost','sales','admin','rd','surcharge'])+f('credit_signed_FY25')
    core9m26=D(frozen('base_results')['baseline']['nine_months']['core_ebit'])
    ttm_ebit=core25-core9m25+core9m26
    nonop_net=(eq['excess_liquid_assets']+eq['illiquid_financial_assets']+eq['financial_other_receivable']-
               eq['short_debt']-eq['lease_debt']-eq['endorsed_bill_financing']-eq['nci_value_proxy']-eq['employee_past_service_claims'])
    ev=marketcap-nonop_net
    q4_parent=earn[2026]-f('parent_net_profit_9m');ftm=q4_parent*D(49)/92+earn[2027]*D(316)/365
    shares_million=D(inp['shares'])/1000000
    eps26=earn[2026]/shares_million;eps31=earn[2031]/shares_million
    cagr=(eps31/eps26)**(D(1)/5)-1;one=earn[2027]/earn[2026]-1
    rows=[dict(metric='PE（TTM）',numerator=marketcap,denominator=ttm_np,value=marketcap/ttm_np,period='2025FY−2025前三季＋2026前三季',note='同日总股数×未复权含权价，分母归母净利含金融收益'),
      dict(metric='预测年度PE（2026E）',numerator=marketcap,denominator=earn[2026],value=marketcap/earn[2026],period='2026全年实绩＋预测',note='归母盈利桥，不是NOPAT'),
      dict(metric='预测年度PE（2027E）',numerator=marketcap,denominator=earn[2027],value=marketcap/earn[2027],period='2027完整年度',note='归母盈利桥；与FTM分开'),
      dict(metric='未来12个月PE（平滑代理）',numerator=marketcap,denominator=ftm,value=marketcap/ftm,period='2026-11-13—2027-11-12',note='2026剩余归母＋2027归母×316/365；2027季节性未识别'),
      dict(metric='PB（9月底披露）',numerator=marketcap,denominator=f('parent_book'),value=marketcap/f('parent_book'),period='2026-09-30',note='归母净资产，不用含少数合计'),
      dict(metric='PB（估值日滚动代理）',numerator=marketcap,denominator=base['book_roll']['parent_book_cutoff'],value=marketcap/base['book_roll']['parent_book_cutoff'],period='2026-11-12条件估计',note='前三季披露＋43天归母/SBC/分红调整'),
      dict(metric='PS（TTM）',numerator=marketcap,denominator=ttm_rev,value=marketcap/ttm_rev,period='TTM至2026-09-30',note='股权市值/合并收入；非EV/S'),
      dict(metric='PEG（2027E PE／2027盈利增长百分点）',numerator=marketcap/earn[2027],denominator=one*100,value=(marketcap/earn[2027])/(one*100) if one>0 else None,period='2027E相对2026E',note='预测归母下降时不适用，不展示负PEG为便宜'),
      dict(metric='PEG（2026E PE／2026E—2031E EPS CAGR百分点）',numerator=marketcap/earn[2026],denominator=cagr*100,value=(marketcap/earn[2026])/(cagr*100) if cagr>0 else None,period='2026E—2031E，五年',note='PE与增长基期同为2026E；固定405984426股，EPS CAGR等于归母CAGR；增长率用百分点，不与一年PEG混用'),
      dict(metric='EV／核心EBIT（TTM）',numerator=ev,denominator=ttm_ebit,value=ev/ttm_ebit,period='估值日权益桥；核心EBIT滚动至9月底',note='EV含支持价值，核心EBIT排除支持和金融；不可直接套软件同行标准EBIT倍数')]
    return dict(marketcap=marketcap,ttm_parent_profit=ttm_np,ttm_revenue=ttm_rev,ttm_core_ebit=ttm_ebit,
      earnings_FTM=ftm,growth_2027=one,parent_profit_cagr_2026_2031=cagr,eps_2026=eps26,eps_2031=eps31,eps_cagr_2026_2031=cagr,market_ev=ev,rows=rows)

def build_all(inp):
    confirm_inputs(inp);bridge=asof_bridge(inp)
    c0,_=core_for(inp['scenarios']['base']);e0=enterprise_for(c0,inp['scenarios']['base']);np0=operating_nopat_2027(c0,e0)
    cases={k:evaluate(inp,v,bridge,np0) for k,v in inp['scenarios'].items()}
    original=D(frozen('dcf_model')['terminal']['operating_asset_value'])
    assert abs(D(cases['base']['dcf']['terminal']['operating_asset_value'])-original)<D('1e-20'),'基准经营范围复现失败'
    grid=[];target=D(inp['unadjusted_cum_dividend_price']);lo=D(0);hi=D(inp['reverse_test']['numerical_extension_upper'])
    for x in ['0','.05','.10','.15','.20','.25']:
        z=evaluate(inp,inp['scenarios']['base'],bridge,np0,D(x));grid.append(dict(delta=D(x),per_share=z['equity_bridge']['per_share'],revenue_2027=z['core']['annual'][0]['revenue'],revenue_2031=z['core']['annual'][-1]['revenue'],operating_value=z['valuation_cash']['terminal']['operating_value']))
    if grid[-1]['per_share']>=target:
        for _ in range(48):
            mid=(lo+hi)/2;z=evaluate(inp,inp['scenarios']['base'],bridge,np0,mid)
            if z['equity_bridge']['per_share']<target:lo=mid
            else:hi=mid
        root=(lo+hi)/2;z=evaluate(inp,inp['scenarios']['base'],bridge,np0,root)
        reverse=dict(parameter=inp['reverse_test'],root_delta=root,forward_price=z['equity_bridge']['per_share'],residual=z['equity_bridge']['per_share']-target,
          revenue_2027=z['core']['annual'][0]['revenue'],growth_2027=z['core']['annual'][0]['revenue_growth'],revenue_2031=z['core']['annual'][-1]['revenue'],
          core_margin_2031=z['core']['annual'][-1]['core_margin'],fcff_2031=z['valuation_cash']['cash_schedule'][5]['dcf_fcff'],
          inside_research_range=root<=D('.15'),grid=grid,forward_replay=z)
    else:reverse=dict(parameter=inp['reverse_test'],root_delta=None,inside_research_range=False,grid=grid,reason='在数值延伸上界仍低于目标价；不继续外推')
    sensitivity=[];base=cases['base'];cash=base['valuation_cash']['cash_schedule'];st=base['valuation_cash']['stable_first']
    np36=D(base['dcf']['transition'][-1]['nopat']);rr=D(st['new_return']);wb=D(base['valuation_cash']['terminal']['wacc'])
    for shift in ['-.01','-.005','0','.005','.01']:
        k=wb+D(shift)
        for growth in ['.01','.02','.03']:
            g=D(growth);lastcf=np36*(1-g/rr);first=np36*(1+g)*(1-g/rr)
            pv=sum((lastcf if x['year']==2036 else D(x['dcf_fcff']))/(1+k)**D(x['t_years']) for x in cash)
            pvterm=first/(k-g)/(1+k)**D(cash[-1]['t_years'])
            av={'terminal':{'operating_value':pv+pvterm}}
            eq=equity(inp,av,base['core'],base['enterprise'],bridge,np0)
            sensitivity.append(dict(wacc=k,g=g,last_fcff=lastcf,stable_first_fcff=first,operating_value=pv+pvterm,per_share=eq['per_share']))
    neutralI=np36*D('.02')/wb;neutral_first=D(st['nopat'])*(1-D('.02')/wb)
    neutral_exp=sum((np36-neutralI if x['year']==2036 else D(x['dcf_fcff']))*D(x['discount_factor']) for x in cash)
    neutral_value=neutral_exp+neutral_first/(wb-D('.02'))*D(cash[-1]['discount_factor'])
    no_excess=equity(inp,{'terminal':{'operating_value':neutral_value}},base['core'],base['enterprise'],bridge,np0)
    return dict(identity=inp['version_identity'],valuation_date=inp['valuation_date'],inputs_sha256=sha(H/'inputs.json'),model_formula_sha256=sha(H/'model.py'),
       asof_bridge=bridge,scenarios=cases,multiples=multiples(inp,cases['base'],bridge),price_condition=reverse,sensitivity=sensitivity,no_incremental_excess_return=no_excess,
       original_baseline_operating_value=original,original_models_not_scenarios=['11.26第四轮85.09元条件模型','11月12日旧冻结92.76元模型'])
