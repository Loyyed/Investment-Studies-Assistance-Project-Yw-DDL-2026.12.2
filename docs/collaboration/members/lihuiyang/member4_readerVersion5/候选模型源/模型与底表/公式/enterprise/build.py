"""Enterprise FCFF scope overlay. Does not change the accepted core forecast."""
import argparse
import csv
import hashlib
import json
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec=44
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def encode(v):
    if isinstance(v,D):return str(v)
    raise TypeError(type(v))
def numbers(o):return {k:D(str(v)) for k,v in o.items()}


def load():
    data=json.loads((HERE/'inputs.json').read_text())
    for key,s in data['sources'].items():
        assert sha(ROOT/s['path'])==s['sha256'],('来源变化须先审核',key)
        assert s['disclosed_at'] is None or s['disclosed_at']<='2026-11-12'
    core=json.loads((ROOT/data['sources']['core_model']['path']).read_text())
    prior=json.loads((ROOT/data['sources']['base_results']['path']).read_text())['baseline']
    bi=json.loads((ROOT/data['sources']['base_inputs']['path']).read_text())
    facts={g:numbers(v['values']) for g,v in data['facts'].items()}
    return data,core,prior,bi,facts


def fact(bi,g,k):return D(bi['facts'][g][k]['value'])/1000000


def calculate(data,core,prior,bi,f):
    s25,s26=f['support_FY25'],f['support_H126']
    recurring25=s25['government']-s25['nonrecurring_government']
    recurring26=s26['government']-s26['nonrecurring_government']
    # FY25 mature-scene revenue is a business-scale proxy, not an eligible software tax base.
    mature25=sum(f['mature_FY25'][k] for k in ['plane','tube','three_d'])
    matureH1=sum(fact(bi,'H126','rev_'+str(i)) for i in range(3))
    intensity25=recurring25/mature25;intensity26=recurring26/matureH1
    intensity=(intensity25+intensity26)/2
    cost25=fact(bi,'FY25','cost');costH1=sum(fact(bi,'H126','cost_'+str(i)) for i in range(4))
    manufacturing_intensity=(s25['manufacturing_credit']/cost25+s26['manufacturing_credit']/costH1)/2
    bank_intensity=f['H126_misc']['bank_fee']/sum(fact(bi,'H126','rev_'+str(i)) for i in range(4))
    year26=numbers(prior['annual']);b26=numbers(prior['balances']['dec31_forecast']);sep_core=numbers(prior['balances']['sep30'])
    payroll26=D(core['initial_2026']['payroll_accrual_proxy'])
    cap_vat_carry=D(data['assumptions']['capital_vat_carry_rate']['value'])
    operating_input_rate=(f['FY25_U']['input_vat']+f['FY25_U']['uncertified_vat']-cap_vat_carry*fact(bi,'FY25','cash_capex'))/cost25
    vat_payable_rate=f['FY25_U']['vat_payable']/cost25
    other_tax_rate=f['FY25_U']['other_business_taxes']/fact(bi,'FY25','surcharge')
    pending_rate=f['FY25_U']['pending_output_vat']/f['mature_FY25']['customer_deposit']
    # Allowance allocation is an explicitly narrow proxy. These loans/sale claims stop growing outside operations.
    nonop_ar=(f['H126_U']['employee_loans']+f['H126_U']['equity_sale_receivable'])*f['H126_U']['other_ar_net']/f['H126_U']['other_ar_gross']
    op_ar26=b26['other_ar']-nonop_ar
    accrued26=f['H126_U']['accrued_expenses'];unknown_ap26=b26['operating_other_ap']-accrued26
    exfee26=sum(D(core['initial_2026']['annual'][k])-D(core['initial_2026']['annual']['da'])*D(core['da_allocation'][k]) for k in ['sales','admin','rd'])
    def u_balance(label,rev,cost,surcharge,cashcap,payroll,old_ar,old_ap,deposit,fee_ex_da,sep=False):
        scale=rev/year26['revenue']
        vat_assets=(f['Q326_U']['other_current_assets']-f['H126_U']['prepaid_tax']) if sep else operating_input_rate*cost+cap_vat_carry*cashcap
        # sep's cost/surcharge inputs are annualized 9M, not full-year forecasts.
        vat_liability=vat_payable_rate*cost
        business_taxes=other_tax_rate*surcharge
        normal_payroll_tax=f['FY25_U']['pit_payable']*payroll/f['FY25_reconciliation']['payroll_increase']
        pending=pending_rate*deposit
        op_ar=op_ar26*(D(1) if sep else scale)
        op_ap=accrued26*(D(1) if sep else fee_ex_da/exfee26)+unknown_ap26
        reclass_ar=op_ar-old_ar
        reclass_ap=op_ap-old_ap
        u=vat_assets-vat_liability-business_taxes-normal_payroll_tax-pending+reclass_ar-reclass_ap
        return dict(period=label,vat_assets=vat_assets,vat_payable=vat_liability,other_business_taxes=business_taxes,
                    normal_payroll_tax=normal_payroll_tax,pending_output_vat=pending,
                    old_other_ar=old_ar,new_operating_other_ar=op_ar,old_other_ap=old_ap,new_operating_other_ap=op_ap,
                    other_ar_scope_change=reclass_ar,other_ap_scope_change=reclass_ap,
                    u=u,prepaid_tax_outside_nwc=f['H126_U']['prepaid_tax'],
                    existing_financial_employee_and_equity_receivable=nonop_ar,
                    unknown_ap_held_constant=unknown_ap26)
    deposit_share=f['mature_FY25']['customer_deposit']/(f['mature_FY25']['discount_liability']+f['mature_FY25']['customer_deposit'])
    sep=u_balance('2026-09-30估计',year26['revenue'],fact(bi,'Q326','cost')*365/273,
                  fact(bi,'Q326','surcharge')*365/273,year26['cash_capex'],payroll26,
                  sep_core['other_ar'],sep_core['operating_other_ap'],sep_core['contract_liability']*deposit_share,exfee26,True)
    end26=u_balance('2026-12-31预测',year26['revenue'],year26['cost'],year26['surcharge'],year26['cash_capex'],payroll26,
                    b26['other_ar'],b26['operating_other_ap'],b26['contract_liability']*deposit_share,exfee26)
    alpha=D(43)/92;beta=D(49)/92
    cut={k:sep[k]+(end26[k]-sep[k])*alpha for k in sep if k!='period'};cut['period']='2026-11-12估计'
    rows=[];balances=[sep,cut,end26];supports=[]
    q4=numbers(prior['q4']);matureq4=sum(D(g['revenue']) for g in prior['groups'][:3])
    support_days=D(data['assumptions']['support_receivable_days']['value'])
    def support_row(year,mature,cost,payroll,rate,share=D(1),receivable_begin=D(0)):
        recurring=mature*intensity
        manufacturing=cost*manufacturing_intensity if year<=2027 else D(0)
        fee=D(0) if year==2026 else s26['withholding_fee']*payroll/payroll26
        gross=recurring+manufacturing+fee
        tax=gross*rate
        receivable_end=recurring*(4 if year==2026 else 1)*support_days/365
        receivable_change=receivable_end-receivable_begin
        return dict(year=year,mature_business_scale=mature,recurring_government_proxy=recurring,
                    manufacturing_vat_credit=manufacturing,withholding_service_fee=fee,
                    gross_support=gross,support_receivable_begin=receivable_begin,support_receivable_end=receivable_end,
                    support_receivable_increase=receivable_change,gross_cash_or_vat_payment_saving=gross-receivable_change,
                    support_cash_tax=tax,net_support_cash=gross-tax-receivable_change,share=share)
    s=support_row(2026,matureq4,q4['cost'],payroll26,D('0.13'),beta)
    supports.append(dict(period='2026Q4全季预测',**s))
    bank=q4['revenue']*bank_intensity*beta
    rows.append(dict(year=2026,period='11月12日收盘后至年末',original_core_fcff=D(prior['future_only']['fcff']),
                     gross_recurring_government=s['recurring_government_proxy']*beta,
                     manufacturing_credit=s['manufacturing_vat_credit']*beta,withholding_fee=D(0),
                     gross_support=s['gross_support']*beta,support_cash_tax=s['support_cash_tax']*beta,
                     support_receivable_change=s['support_receivable_increase']*beta,support_net_cash=s['net_support_cash']*beta,
                     u_begin=cut['u'],u_end=end26['u'],delta_u=end26['u']-cut['u'],
                     bank_fee=bank,bank_tax_saving=bank*D('.13'),sbc_addback=D(0)))
    prev=end26;prev_support_receivable=s['support_receivable_end']
    for i,r in enumerate(core['annual']):
        year=r['year'];rr=numbers({k:v for k,v in r.items() if v is not None})
        b=numbers(core['balances'][i]);payroll=D(core['payroll'][i]['accrual_proxy'])
        mature=sum(D(g['revenue']) for g in core['groups'] if g['year']==year and g['group'] in ['平面','管材','三维'])
        sr=support_row(year,mature,rr['cost'],payroll,rr['tax_rate'],receivable_begin=prev_support_receivable);supports.append(dict(period=str(year)+'全年',**sr))
        prev_support_receivable=sr['support_receivable_end']
        u=u_balance(str(year)+'-12-31预测',rr['revenue'],rr['cost'],rr['surcharge'],rr['cash_capex'],payroll,
                    b['other_ar'],b['operating_other_ap'],b['deposit'],sum(rr[k+'_ex_da'] for k in ['sales','admin','rd']))
        balances.append(u);bank=rr['revenue']*bank_intensity
        rows.append(dict(year=year,period=str(year)+'全年',original_core_fcff=rr['core_fcff_excluding_support'],
                         gross_recurring_government=sr['recurring_government_proxy'],manufacturing_credit=sr['manufacturing_vat_credit'],
                         withholding_fee=sr['withholding_service_fee'],gross_support=sr['gross_support'],
                         support_cash_tax=sr['support_cash_tax'],support_receivable_change=sr['support_receivable_increase'],support_net_cash=sr['net_support_cash'],
                         u_begin=prev['u'],u_end=u['u'],delta_u=u['u']-prev['u'],bank_fee=bank,
                         bank_tax_saving=bank*rr['tax_rate'],sbc_addback=D(0)))
        prev=u
    for r in rows:
        r['other_necessary_adjustment']=-r['bank_fee']+r['bank_tax_saving']+r['sbc_addback']
        r['enterprise_fcff']=r['original_core_fcff']+r['support_net_cash']-r['delta_u']+r['other_necessary_adjustment']
        r['identity']='企业FCFF基准代理：含经常经营支持，扣股权薪酬经济成本；无终值或每股价值'
    # Two alternative explanations, not an expanded operating scenario grid.
    alternatives=[]
    for r in rows:
        t=D('.13') if r['year']==2026 else D(core['annual'][r['year']-2027]['tax_rate'])
        haircut=D('.2')*r['gross_recurring_government']*(1-t)
        alternatives.append(dict(year=r['year'],alternative='经常政府剩余仅80%可持续',delta=-haircut,enterprise_fcff=r['enterprise_fcff']-haircut))
    rec30prev=D(0)
    for i,r in enumerate(rows):
        # For 2026, the quarter-to-cutoff interpolation also applies to the new 30-day receivable.
        annual_support=(supports[0]['recurring_government_proxy']*4 if i==0 else supports[i]['recurring_government_proxy'])
        end=annual_support*30/365
        dn=end*beta if i==0 else end-rec30prev
        diff=r['support_receivable_change']-dn
        alternatives.append(dict(year=r['year'],alternative='经常政府支持形成30天期末应收',delta=diff,enterprise_fcff=r['enterprise_fcff']+diff))
        rec30prev=end
    history=historical_bridge(bi,f)
    return dict(adjustment_bridge=rows,support_schedule=supports,u_balances=balances,
                parameters=dict(recurring_intensity_FY25=intensity25,recurring_intensity_H126=intensity26,
                                recurring_intensity_base=intensity,manufacturing_cost_intensity=manufacturing_intensity,
                                operating_input_vat_cost_ratio=operating_input_rate,capital_vat_retained_ratio=cap_vat_carry,
                                vat_payable_cost_ratio=vat_payable_rate,other_tax_surcharge_ratio=other_tax_rate,
                                bank_fee_revenue_ratio=bank_intensity,nonoperating_other_ar_proxy=nonop_ar),
                alternatives=alternatives,historical_reconciliation=history,
                future_cash_sequence=[dict(year=r['year'],period=r['period'],enterprise_fcff=r['enterprise_fcff']) for r in rows],
                preserved_core_2026=D(prior['future_only']['fcff']),
                equity_bridge_requirements=['员工借款及股权转让应收转入非经营资产，价值需核净额及可收回性',
                                            '股份支付经济费用已保留，未来稀释/员工权益只能扣未被该费用路径计价部分，不能机械再全扣',
                                            '金融票据、租赁及股利不作为经营信用；负债/权利归属后续配套'],
                conditional_items=['2026Q3分税种及其他应收拆分为代理','支持剩余非纯软件金额，确认与收现同年为基准',
                                   '预缴税暂归所得税且余额保持不变','资本VAT预算净资源口径及3%暂挂需发票核实',
                                   '不明往来固定名义余额；历史未解释范围差不作预测补差'],
                valuation_computed=False)


def historical_bridge(bi,f):
    h=f['FY25_reconciliation']
    # Reconstruct a full-year operating balance proxy from two disclosed closing dates.
    def historical_balance(year):
        u=f['FY'+str(year)[2:]+'_U']
        if year==2025:
            v={k:fact(bi,'BS2025',k) for k in ['ar_accounts','ar_notes','ar_finance','inventory','prepay','ap','wage','other_ap','contract_liability']}
        else:
            v=f['FY24_main_balance']
        nonop=(u['employee_loans']+u['equity_sale_receivable']+u['interest_receivable'])*u['other_ar_net']/u['other_ar_gross']
        other_op=u['other_ar_net']-nonop
        op_ap=v['ap']-u['capital_ap'];other_ap=v['other_ap']-u['engineering_ap']
        vat_assets=u['input_vat']+u['uncertified_vat']
        tax_liab=u['vat_payable']+u['pit_payable']+u['other_business_taxes']+u['pending_output_vat']
        nwc=sum(v[k] for k in ['ar_accounts','ar_notes','ar_finance','inventory','prepay'])+other_op-op_ap-other_ap-v['wage']-v['contract_liability']+vat_assets-tax_liab
        return dict(year=year,operating_nwc=nwc,nonoperating_other_ar=nonop,operating_other_ar=other_op,
                    input_vat=vat_assets,operating_tax_liabilities=tax_liab,prepaid_tax_outside_nwc=u['prepaid_tax'])
    b24,b25=historical_balance(2024),historical_balance(2025)
    dn=b25['operating_nwc']-b24['operating_nwc'];coretax=h['core_ebit']*D('.13')
    starting=h['core_ebit']-coretax+h['da']-dn
    terms=[dict(item='核心经营现金（资本投入前）',amount=starting,identity='按经营余额差分与13%税代理独立重建'),
           dict(item='经常政府支持剩余',amount=f['support_FY25']['government']-f['support_FY25']['nonrecurring_government'],identity='披露差减，非精确软件退税'),
           dict(item='其他经常经营收益',amount=f['support_FY25']['manufacturing_credit']+f['support_FY25']['withholding_fee'],identity='其他收益附注明确分项'),
           dict(item='历史一次性补助',amount=f['support_FY25']['nonrecurring_government'],identity='仅解释历史CFO，不预测永续'),
           dict(item='财务损益及现金补充调节',amount=-h['net_finance_expense']+h['cf_finance_adjustment'],identity='不等于全部现金利息；范围/应收利息差另保留'),
           dict(item='税代理与披露所得税及递延调节差',amount=coretax-h['income_tax_expense']+h['cf_deferred_tax_asset']+h['cf_deferred_tax_liability'],identity='税费用和非现金税差，现金缴税仍受应收应付范围影响'),
           dict(item='所得税应付及预缴变动',amount=(f['FY25_U']['cit_payable']-f['FY24_U']['cit_payable'])-(f['FY25_U']['prepaid_tax']-f['FY24_U']['prepaid_tax']),identity='应付所得税原数；预缴税种暂归所得税的条件解释，不再包含在经营NWC'),
           dict(item='投资收益与现金调节净额',amount=h['investment_income']+h['cf_investment_adjustment'],identity='主要对应票据贴现损失，非金融回报计入未来经营'),
           dict(item='营业外收支及报废调节',amount=h['nonoperating_income']-h['nonoperating_expense']+h['cf_scrap_adjustment'],identity='仅历史'),
           dict(item='信用损失非现金调节',amount=h['credit_loss'],identity='只复述CFO转换；未来净应收法不机械加回'),
           dict(item='股份支付费用',amount=h['sbc_expense'],identity='历史CFO非现金加回；未来基准保留经济成本'),
           dict(item='股份支付相关资本公积税项',amount=h['sbc_tax_equity'],identity='与上项合计等于补充资料其他61.201614，不冒充纯股份支付')]
    subtotal=sum(r['amount'] for r in terms);residual=h['cfo']-subtotal
    reported_wc=h['cf_inventory_change']+h['cf_operating_receivables_change']+h['cf_operating_payables_change']
    cit_timing=(f['FY25_U']['cit_payable']-f['FY24_U']['cit_payable'])-(f['FY25_U']['prepaid_tax']-f['FY24_U']['prepaid_tax'])
    net_profit_cfo=(h['net_profit']+h['asset_impairment']+h['credit_loss']+h['da']+h['cf_disposal_adjustment']+
                    h['cf_scrap_adjustment']-h['fair_value_income']+h['cf_finance_adjustment']+h['cf_investment_adjustment']+
                    h['cf_deferred_tax_asset']+h['cf_deferred_tax_liability']+reported_wc+h['cf_other'])
    return dict(balances=[b24,b25],delta_nwc=dn,terms=terms,explained_subtotal=subtotal,reported_cfo=h['cfo'],
                unexplained_residual=residual,residual_added_to_forecast=False,
                scope_diagnostic=dict(disclosed_aggregate_working_adjustment=reported_wc,balance_proxy_cash_adjustment=-dn,
                                      income_tax_timing=cit_timing,difference=reported_wc+dn-cit_timing,note='剔除已另列所得税时点后，应收/应付毛额、票据及非现金结转等范围未逐项对齐；只列差额，不设预测补差'),
                independent_reported_net_profit_to_cfo=net_profit_cfo,
                capital_not_deducted='此桥解释CFO，不扣购建或租赁资本；不能拿CFO再扣同一NWC')


def csvout(name,rows):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as s:
        writer=csv.DictWriter(s,list(rows[0]));writer.writeheader();writer.writerows(rows)


def build():
    data,core,prior,bi,f=load();result=calculate(data,core,prior,bi,f)
    model=dict(identity=dict(cutoff=data['cutoff'],unit='CNY million',actor=data['actor'],
                             scope='企业FCFF：含经常经营支持、保留股份报酬经济成本；采用明确经营余额和税款条件'),
               inputs_sha256=sha(HERE/'inputs.json'),formula_sha256=sha(Path(__file__)),
               source_sha256={k:v['sha256'] for k,v in data['sources'].items()},**result)
    (HERE/'模型.json').write_text(json.dumps(model,ensure_ascii=False,indent=2,default=encode)+'\n')
    for name,rows in [('核心到企业FCFF.csv',result['adjustment_bridge']),('经营支持.csv',result['support_schedule']),
                      ('新增经营余额U.csv',result['u_balances']),('替代解释.csv',result['alternatives']),
                      ('推荐DCF现金.csv',result['future_cash_sequence']),('2025经营现金调节.csv',result['historical_reconciliation']['terms'])]:csvout(name,rows)
    from report import render
    render(data,model,f,HERE,ROOT)
    for r in result['adjustment_bridge']:print(r['year'],'原核心',round(r['original_core_fcff'],2),'支持净现金',round(r['support_net_cash'],2),'ΔU',round(r['delta_u'],2),'企业FCFF',round(r['enterprise_fcff'],2))
    print('历史CFO解释小计/披露/未解释差额',*(round(result['historical_reconciliation'][k],4) for k in ['explained_subtotal','reported_cfo','unexplained_residual']))


if __name__=='__main__':
    argparse.ArgumentParser(description=__doc__).parse_args();build()
