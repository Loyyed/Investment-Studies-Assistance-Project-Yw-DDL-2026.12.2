"""One explained 2027—2031 core operating path; never writes the 2026 parent candidate."""
import argparse
import csv
import hashlib
import json
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec=42
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FEE_KEYS=['sales','admin','rd']


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dec(v): return D(str(v))
def encode(v):
    if isinstance(v,D): return str(v)
    raise TypeError(type(v))


def load():
    data=json.loads((HERE/'inputs.json').read_text())
    for key,s in data['sources'].items():
        assert sha(ROOT/s['path'])==s['sha256'],('上游变化，先审核',key)
        assert s['disclosed_at'] is None or s['disclosed_at']<='2026-11-12'
    base_inputs=json.loads((ROOT/data['sources']['base_inputs']['path']).read_text())
    base=json.loads((ROOT/data['sources']['base_results']['path']).read_text(),parse_float=D)['baseline']
    return data,base_inputs,base


def calculate(data,bi,base):
    a=data['assumptions']; av=lambda k:a[k]['value']
    fact=lambda g,k:D(bi['facts'][g][k]['value'])/1000000
    f=lambda k:D(data['facts'][k]['value'])
    base={k:v for k,v in base.items()}
    year26={k:dec(v) for k,v in base['annual'].items()}
    balance26={k:dec(v) for k,v in base['balances']['dec31_forecast'].items()}
    groups26=[]
    h1r=sum(dec(g['h1_revenue_anchor']) for g in base['groups'])
    h1c=sum(dec(g['h1_cost_anchor']) for g in base['groups'])
    q3r=dec(base['nine_months']['revenue'])-h1r
    q3c=dec(base['nine_months']['cost'])-h1c
    # No reported Q3 groups: allocate revenue and cost using different, declared H1 weights.
    for g in base['groups']:
        hr,hc=dec(g['h1_revenue_anchor']),dec(g['h1_cost_anchor'])
        r3=q3r*hr/h1r;c3=q3c*hc/h1c
        r=hr+r3+dec(g['revenue']);c=hc+c3+dec(g['cost'])
        groups26.append(dict(group=g['group'],h1_revenue=hr,h1_cost=hc,q3_revenue_weight=hr/h1r,q3_cost_weight=hc/h1c,
                             q3_revenue_estimate=r3,q3_cost_estimate=c3,q4_revenue=dec(g['revenue']),q4_cost=dec(g['cost']),
                             revenue=r,cost=c,gross=r-c,gross_margin=1-c/r,
                             identity='2026全年分组估计；Q3按H1收入/成本各自权重分配；其他主营/其他业务的H1重分类沿上轮候选'))
    # Visible FY25 fee depreciation establishes an analysis allocation key, not a product fact.
    allocation={k:f(k+'_da_FY25')/f('da_FY25') for k in FEE_KEYS}
    allocation['cost']=1-sum(allocation.values())
    base_cost_da=year26['da']*allocation['cost']
    pre_da_margins=[1-(g['cost']-base_cost_da*g['cost']/year26['cost'])/g['revenue'] for g in groups26]
    ex_da_fees={k:year26[k]-year26['da']*allocation[k] for k in FEE_KEYS}
    ex_da_fees26=ex_da_fees.copy()
    payroll26=f('payroll_FY25')*sum(year26[k] for k in FEE_KEYS)/sum(fact('FY25',k) for k in FEE_KEYS)
    wage_ratio=balance26['wage']/payroll26
    rou_da26=fact('H126','da_rou')*D('1.5')+dec(base['q4']['lease_investment'])
    nonlease_da26=year26['da']-rou_da26
    f0=sum(dec(base['balances']['start'][k]) for k in ['capital_ap','engineering_ap'])
    f26=sum(balance26[k] for k in ['capital_ap','engineering_ap'])
    accrued_add26=year26['cash_capex']+f26-f0
    asset26=f('nonlease_assets_FY25')+accrued_add26-nonlease_da26
    project_classes={k:sum(D(p['capital'][k]) for p in data['projects']) for k in av('project_asset_lives')}
    project_total=sum(project_classes.values())
    project_credit26=accrued_add26*D(av('project_2026_allocation'))
    project_remaining=project_total-project_credit26
    project_rd=sum(D(p['rd']) for p in data['projects'])
    project_wc=sum(D(p['working_capital']) for p in data['projects'])
    rd_credit26=min(project_rd,2*f('project_payroll_H126'))
    remaining_rd=project_rd-rd_credit26
    initial=dict(year=2026,annual=year26,groups=groups26,balances=balance26,
                 nonlease_da=nonlease_da26,rou_da=rou_da26,payroll_accrual_proxy=payroll26,
                 wage_end_ratio=wage_ratio,nonlease_assets_end=asset26,project_cip=project_credit26,
                 rou_assets_end=fact('Q326','rou_net'),capital_purchase_addition=accrued_add26)
    cohort=[];rows=[];groups=[];wages=[];capital=[];balance_rows=[]
    prev_r=[g['revenue'] for g in groups26];prev_total=year26['revenue']
    prev_bal=balance26;prev_assets=asset26;prev_rou=initial['rou_assets_end'];prev_nonlease_da=nonlease_da26
    cip=project_credit26;cum_project=project_credit26
    pp_rate=fact('BS2025','prepay')/fact('FY25','cost')
    discount_rate=D('114.10628420')/fact('FY25','revenue')
    deposit_rate=D('18.28128111')/fact('FY25','revenue')
    for idx,year in enumerate(data['years']):
        rev=[prev_r[j]*(1+D(av('group_growth')[j][idx])) for j in range(5)]
        total=sum(rev);delta_revenue=total-prev_total
        maintenance=D(av('maintenance_multiple'))*prev_nonlease_da
        scheduled_project=project_remaining*D(av('project_payment_weights')[idx])
        growth_floor=max(delta_revenue,D(0))/D(av('capital_efficiency'))
        nonproject_growth=max(growth_floor-scheduled_project,D(0))
        growth_investment=scheduled_project+nonproject_growth
        purchase_additions=maintenance+growth_investment
        # Capital payables constant in this path: cash purchases == accrued additions.
        cash_capex=purchase_additions
        legacy_da=nonlease_da26*(1-D(av('legacy_da_runoff')))**(idx+1)
        life=D(av('other_asset_life'))
        cohort_da=sum(c['amount']/life for c in cohort)
        current_cohort=maintenance+nonproject_growth
        cohort_da+=current_cohort/life/2
        project_da=sum(value/D(av('project_asset_lives')[key]) for key,value in project_classes.items()) if year>=2029 else D(0)
        nonlease_da=legacy_da+cohort_da+project_da
        lease_da=prev_rou/D(av('lease_life'))
        lease_growth=max(delta_revenue,D(0))*initial['rou_assets_end']/year26['revenue']
        lease_additions=lease_da+lease_growth
        rou_end=prev_rou+lease_additions-lease_da
        total_da=nonlease_da+lease_da
        ex_cost=[rev[j]*(1-pre_da_margins[j]-D(av('pre_da_gm_offsets')[j][idx])) for j in range(5)]
        total_ex_cost=sum(ex_cost)
        cost_da=total_da*allocation['cost']
        costs=[ex_cost[j]+cost_da*ex_cost[j]/total_ex_cost for j in range(5)]
        cost=sum(costs)
        for j in range(5):
            groups.append(dict(year=year,group=groups26[j]['group'],growth=D(av('group_growth')[j][idx]),
                               revenue=rev[j],cost_ex_da=ex_cost[j],allocated_da=costs[j]-ex_cost[j],
                               cost=costs[j],gross=rev[j]-costs[j],gross_margin=1-costs[j]/rev[j],
                               pre_da_margin=1-ex_cost[j]/rev[j],identity='预测假设；非量价披露'))
        fees={}
        for k in FEE_KEYS:
            ex_da_fees[k]*=1+D(av(k+'_ex_da_growth')[idx])
            fees[k]=ex_da_fees[k]+total_da*allocation[k]
        surcharge=total*fact('FY25','surcharge')/fact('FY25','revenue')
        credit=total*D(bi['assumptions']['credit_rate']['value'])
        ebit=total-cost-sum(fees.values())-surcharge-credit
        tax_rate=D(av('cash_tax_rates')[idx]);tax=max(ebit,D(0))*tax_rate
        payroll=payroll26*sum(ex_da_fees.values())/sum(ex_da_fees26.values())
        wage_end=payroll*wage_ratio
        paid_prior=prev_bal['wage']
        paid_current=payroll-wage_end
        payroll_paid=paid_prior+paid_current
        bal=dict(ar=total*D(av('ar_days')[idx])/365,inventory=cost*D(av('inventory_days')[idx])/365,
                 prepay=cost*pp_rate,other_ar=balance26['other_ar']*total/year26['revenue'],
                 operating_ap=cost*D(av('ap_days')[idx])/365,discount=total*discount_rate,
                 deposit=total*deposit_rate,wage=wage_end,
                 operating_other_ap=balance26['operating_other_ap']*total/year26['revenue'],
                 capital_ap=balance26['capital_ap'],engineering_ap=balance26['engineering_ap'])
        bal['contract_liability']=bal['discount']+bal['deposit']
        bal['nwc']=sum(bal[k] for k in ['ar','inventory','prepay','other_ar'])-sum(bal[k] for k in ['operating_ap','contract_liability','wage','operating_other_ap'])
        dn=bal['nwc']-prev_bal['nwc']
        capex=cash_capex+lease_additions
        reinvestment=capex-total_da+dn
        fcff=ebit-tax-reinvestment
        nonlease_end=prev_assets+purchase_additions-nonlease_da
        cip_open=cip;transfer=cip_open+scheduled_project if year==2028 else D(0)
        cip=cip_open+scheduled_project-transfer;cum_project+=scheduled_project
        rd_program=remaining_rd*D(av('project_payment_weights')[idx])
        row=dict(year=year,revenue=total,revenue_growth=delta_revenue/prev_total,cost=cost,gross=total-cost,
                 gross_margin=1-cost/total,**fees,surcharge=surcharge,credit=credit,core_ebit=ebit,
                 core_margin=ebit/total,tax_rate=tax_rate,tax_expense_proxy=tax,cash_operating_tax=tax,nopat=ebit-tax,
                 nonlease_da=nonlease_da,lease_da=lease_da,da=total_da,maintenance=maintenance,
                 project_expansion=scheduled_project,nonproject_expansion=nonproject_growth,
                 growth_fixed_investment=growth_investment,cash_capex=cash_capex,
                 lease_replacement=lease_da,lease_growth=lease_growth,lease_resource_additions=lease_additions,
                 capex=capex,nwc_begin=prev_bal['nwc'],nwc_end=bal['nwc'],delta_nwc=dn,
                 net_reinvestment=reinvestment,core_fcff_excluding_support=fcff,
                 operating_support_cash=None,unclassified_nwc_change=None,fcff_including_all_support_and_balances=None,
                 nonlease_assets_begin=prev_assets,nonlease_assets_end=nonlease_end,
                 rou_assets_begin=prev_rou,rou_assets_end=rou_end,project_rd_within_company_rd=rd_program,
                 total_rd_ex_da=ex_da_fees['rd'],
                 da_in_cost=cost_da,**{k+'_ex_da':ex_da_fees[k] for k in FEE_KEYS})
        rows.append(row)
        balance_rows.append(dict(year=year,**bal))
        wages.append(dict(year=year,begin=prev_bal['wage'],accrual_proxy=payroll,
                          paid_prior_proxy=paid_prior,paid_current_proxy=paid_current,total_paid_proxy=payroll_paid,
                          end=wage_end,net_liability_increase=wage_end-prev_bal['wage'],
                          identity='全年清偿旧薪酬的安排假设；本年新计提与年末应付均为代理；FCFF仅使用负债净变动'))
        capital.append(dict(year=year,maintenance=maintenance,project_capital_payment=scheduled_project,
                            revenue_growth_fixed_floor=growth_floor,nonproject_growth_topup=nonproject_growth,
                            total_cash_capex=cash_capex,noncash_lease_additions=lease_additions,
                            cip_begin=cip_open,project_additions=scheduled_project,transfer_in_service=transfer,cip_end=cip,
                            legacy_da=legacy_da,other_cohorts_da=cohort_da,project_da=project_da,
                            nonlease_da=nonlease_da,lease_da=lease_da,
                            nonlease_assets_end=nonlease_end,rou_assets_end=rou_end))
        cohort.append(dict(year=year,amount=current_cohort))
        prev_r=rev;prev_total=total;prev_bal=bal;prev_assets=nonlease_end;prev_rou=rou_end;prev_nonlease_da=nonlease_da
    return dict(initial_2026=initial,group_estimates_2026=groups26,annual=rows,groups=groups,balances=balance_rows,
                payroll=wages,capital=capital,da_allocation=allocation,
                project_budget=dict(by_class=project_classes,total_capital=project_total,total_rd=project_rd,
                                    total_working_capital=project_wc,project_credit_2026=project_credit26,
                                    remaining_capital=project_remaining,rd_credit_2026_proxy=rd_credit26,
                                    remaining_rd_within_expense=remaining_rd,capital_fully_funded_by_2028=cum_project),
                cash_schedule=[dict(year=2026,period='2026-11-12收盘后—12-31',core_fcff=dec(base['future_only']['fcff']),identity='承接用户暂采用的2026条件FCFF，不改116.02口径')]
                    +[dict(year=r['year'],period=str(r['year'])+'完整年度',core_fcff=r['core_fcff_excluding_support'],identity='基准预测；支持现金及未分类经营余额待估') for r in rows],
                support=dict(status='明确排除于本条核心数值；非断言为零',cash_amount_by_year={str(y):None for y in data['years']},
                             software_vat_tax_base=None,input_vat_allocation=None,refund_receivable=None,
                             reason='场景收入不是合格软件税基；收到税费返还和经常政府补助剩余不能直接当软件退税',
                             formula_for_future_scope='完整FCFF=本条核心FCFF+经营支持净现金（扣增量所得税与占款）-未覆盖经营净余额增量U'),
                horizon_status=dict(stable_2031=False,reason=['五组增速与份额仍变化','项目折旧及资源替换尚在演化','现金税与人员计划仍为条件代理','新项目回报及持续竞争优势未证实','经营支持与未分类余额尚未完成范围衔接'],
                                    terminal_computed=False,per_share_computed=False))


def csvout(name,rows):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,list(rows[0]));writer.writeheader();writer.writerows(rows)


def build():
    data,bi,base=load();model=calculate(data,bi,base)
    out=dict(identity=dict(cutoff=data['cutoff'],unit='CNY million',actor='Codex Agent条件基准预测',version=data['schema'],
                           scope='2026剩余期间＋2027—2031；原2026—2030实验独立保留；无新增敏感性、终值或每股价值'),
             input_sha256=sha(HERE/'inputs.json'),formula_sha256=sha(Path(__file__)),
             source_sha256={k:v['sha256'] for k,v in data['sources'].items()},**model)
    (HERE/'模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=encode)+'\n')
    for name,rows in [('2026五组全年估计.csv',model['group_estimates_2026']),('逐年经营与FCFF.csv',model['annual']),
                      ('五组逐年预测.csv',model['groups']),('营运余额.csv',model['balances']),('薪酬滚动.csv',model['payroll']),
                      ('资本与转固.csv',model['capital']),('进入后续DCF的核心现金.csv',model['cash_schedule'])]:csvout(name,rows)
    write_report(data,out,base)
    print('已重建一条2027—2031基准路径，保留2026剩余核心现金',model['cash_schedule'][0]['core_fcff'])
    for r in model['annual']:print(r['year'],'收入',round(r['revenue'],2),'毛利率',round(100*r['gross_margin'],2),'FCFF',round(r['core_fcff_excluding_support'],2))


def write_report(data,m,base):
    # Kept in a separate function so the numerical model remains reviewable.
    from report import render
    render(data,m,base,HERE,ROOT)


if __name__=='__main__':
    argparse.ArgumentParser(description=__doc__).parse_args();build()
