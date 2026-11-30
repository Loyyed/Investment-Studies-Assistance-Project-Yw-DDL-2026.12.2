"""Transition plus operating-asset DCF. Upstream snapshots remain read-only."""
import csv, hashlib, json
from datetime import date
from decimal import Decimal as D, getcontext
from pathlib import Path
getcontext().prec=44
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x):
    if isinstance(x,D):return str(x)
    raise TypeError(type(x))
def loadjson(p):return json.loads(p.read_text())
def write(n,v):(HERE/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=enc)+'\n')
def csvout(n,rows):
    with (HERE/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def calculate(d,c,e,ei):
    a={k:v['value'] for k,v in d['assumptions'].items()};v=lambda k:D(a[k]);blend=lambda x,z,w:x+(z-x)*w
    r31=c['annual'][-1];b31=c['balances'][-1];u31=e['u_balances'][-1];p31=c['payroll'][-1]
    n=lambda x:D(x)
    groups31=c['groups'][-5:];revs=[n(g['revenue']) for g in groups31];gm31=[n(g['gross_margin']) for g in groups31]
    R31=n(r31['revenue']);fee_keys=['sales','admin','rd'];fr31={k:n(r31[k])/R31 for k in fee_keys}
    F31=n(r31['nonlease_assets_end']);L31=n(r31['rou_assets_end']);A31=n(r31['nonlease_da'])/R31
    par=e['parameters'];f={k:{j:D(z) for j,z in q['values'].items()} for k,q in ei['facts'].items()}
    ex31=sum(n(r31[k+'_ex_da']) for k in fee_keys);pay31=n(p31['accrual_proxy']);wager=n(b31['wage'])/pay31
    old31nwc=n(b31['nwc'])+n(u31['u']);nwcprev=old31nwc+D(e['adjustment_bridge'][-1].get('support_receivable_end','0'))
    unknown=n(u31['unknown_ap_held_constant']);accrued31=n(u31['new_operating_other_ap'])-unknown
    int31=n(par['recurring_intensity_base']);bankr=n(par['bank_fee_revenue_ratio'])
    support_fee_rate=n(e['adjustment_bridge'][-1]['withholding_fee'])/pay31
    pending_rate=n(u31['pending_output_vat'])/n(b31['deposit'])
    allocation={k:n(x) for k,x in c['da_allocation'].items()}
    prevF=F31;prevL=L31;previousWage=n(b31['wage']);last_rev=R31
    rows=[];groups=[];balances=[];capital=[];payroll=[]
    for year in range(2032,2039):
        idx=min(year-2032,4);w=n(a['transition_weights'][idx])
        growth=[n(a['group_growth'][j][idx]) if year<=2036 else v('terminal_g') for j in range(5)]
        revs=[x*(1+gr) for x,gr in zip(revs,growth)];R=sum(revs)
        gm=[blend(gm31[j],n(a['group_gm_terminal'][j]),w) for j in range(5)]
        costs=[revs[j]*(1-gm[j]) for j in range(5)];cost=sum(costs)
        fees={k:R*blend(fr31[k],n(a['fee_ratios_terminal'][k]),w) for k in fee_keys}
        sur=R*n(r31['surcharge'])/R31;credit=R*n(r31['credit'])/R31
        ebit=R-cost-sum(fees.values())-sur-credit
        tax=blend(n(r31['tax_rate']),v('tax_terminal'),w)
        fixed_ratio=blend(F31/R31,v('net_fixed_assets_revenue_terminal'),w)
        fend=R*fixed_ratio
        nda=R*blend(A31,v('da_net_fixed_assets_terminal')*v('net_fixed_assets_revenue_terminal'),w)
        lend=R*L31/R31
        lda=blend(prevL/D(3),lend/D(3),w)
        da=nda+lda;maintenance=nda;expansion=fend-prevF;cap=maintenance+expansion
        lease_growth=lend-prevL;lease_add=lda+lease_growth
        fee_ex=sum(fees[k]-da*allocation[k] for k in fee_keys)
        pay=pay31*fee_ex/ex31;wage=pay*wager
        intensity=blend(int31,v('government_intensity_terminal'),w)
        gov=sum(revs[:3])*intensity;whfee=pay*support_fee_rate;bank=R*bankr
        support=gov+whfee;op_ebit=ebit+support-bank;nopat=op_ebit*(1-tax)
        sar=gov*blend(D(e['adjustment_bridge'][-1].get('support_receivable_days','0')),v('support_receivable_days_terminal'),w)/365
        # Four years normalize clearance: extraordinary capacity VAT does not stay trapped forever.
        normal_cap=nda+fend*v('terminal_g')/(1+v('terminal_g'))
        vat_cap_basis=blend(cap,normal_cap,w)
        b=dict(year=year,ar=R*blend(n(b31['ar'])/R31*365,v('ar_days_terminal'),w)/365,
          inventory=cost*blend(n(b31['inventory'])/n(r31['cost'])*365,v('inventory_days_terminal'),w)/365,
          prepay=cost*n(b31['prepay'])/n(r31['cost']),
          operating_other_ar=R*n(u31['new_operating_other_ar'])/R31,
          operating_ap=cost*blend(n(b31['operating_ap'])/n(r31['cost'])*365,v('ap_days_terminal'),w)/365,
          discount=R*n(b31['discount'])/R31,deposit=R*n(b31['deposit'])/R31,wage=wage,
          operating_other_ap=accrued31*fee_ex/ex31+unknown,
          vat_assets=cost*n(par['operating_input_vat_cost_ratio'])+vat_cap_basis*n(par['capital_vat_retained_ratio']),
          vat_payable=cost*n(par['vat_payable_cost_ratio']),other_business_taxes=sur*n(par['other_tax_surcharge_ratio']),
          normal_payroll_tax=n(u31['normal_payroll_tax'])*pay/pay31,
          pending_output_vat=R*n(b31['deposit'])/R31*pending_rate,support_receivable=sar)
        b['nwc']=sum(b[k] for k in ['ar','inventory','prepay','operating_other_ar','vat_assets','support_receivable'])-sum(b[k] for k in ['operating_ap','discount','deposit','wage','operating_other_ap','vat_payable','other_business_taxes','normal_payroll_tax','pending_output_vat'])
        dn=b['nwc']-nwcprev;reinv=cap+lease_add-da+dn;fcff=nopat-reinv
        r=dict(year=year,revenue=R,growth=R/last_rev-1,gross=R-cost,cost=cost,gross_margin=1-cost/R,
          sales=fees['sales'],admin=fees['admin'],rd=fees['rd'],surcharge=sur,credit=credit,
          core_ebit=ebit,core_margin=ebit/R,government_intensity=intensity,recurring_government=gov,
          withholding_fee=whfee,manufacturing_credit=D(0),gross_support=support,bank_fee=bank,
          operating_ebit_including_support=op_ebit,tax_rate=tax,cash_operating_tax=op_ebit*tax,nopat=nopat,
          nonlease_da=nda,lease_da=lda,da=da,maintenance=maintenance,expansion=expansion,cash_capex=cap,
          lease_replacement=lda,lease_growth=lease_growth,lease_additions=lease_add,
          nonlease_assets_begin=prevF,nonlease_assets_end=fend,rou_assets_begin=prevL,rou_assets_end=lend,
          nwc_begin=nwcprev,nwc_end=b['nwc'],delta_nwc=dn,net_reinvestment=reinv,enterprise_fcff=fcff,
          vat_capital_base=vat_cap_basis,normal_capex_runrate=normal_cap,
          support_cash_tax=support*tax,support_receivable_end=sar,
          identity='研究过渡' if year<=2036 else '稳定期展开验证；2037进入终值，2038不另加现值')
        rows.append(r);balances.append(b)
        payroll.append(dict(year=year,begin=previousWage,accrual=pay,end=wage,paid=previousWage+pay-wage,net_liability_change=wage-previousWage))
        capital.append({k:r[k] for k in ['year','nonlease_assets_begin','nonlease_assets_end','nonlease_da','maintenance','expansion','cash_capex','rou_assets_begin','rou_assets_end','lease_da','lease_additions','vat_capital_base','normal_capex_runrate']})
        for j in range(5):groups.append(dict(year=year,group=groups31[j]['group'],growth=growth[j],revenue=revs[j],gross_margin=gm[j],cost=costs[j],identity='条件预测，不是分组实绩'))
        prevF=fend;prevL=lend;nwcprev=b['nwc'];previousWage=wage;last_rev=R
    # No forced terminal ROIC. Infer incremental next-year return from fully normalized detail.
    r36,r37,r38=rows[-3:];g=v('terminal_g')
    new_return=(r37['nopat']-r36['nopat'])/r36['net_reinvestment']
    first_cash=r37['nopat']*(1-g/new_return)
    dw=v('debt_weight');ew=1-dw;de=dw/ew;bu=v('asset_beta');bl=bu*(1+(1-v('debt_tax_shield'))*de)
    kd=v('rf')+v('debt_spread');ke=v('rf')+bl*v('erp');wacc=ew*ke+dw*kd*(1-v('debt_tax_shield'))
    cash=[dict(year=x['year'],period=x['period'],fcff=n(x['enterprise_fcff'])) for x in e['future_cash_sequence']]
    cash +=[dict(year=r['year'],period=str(r['year'])+'过渡全年',fcff=r['enterprise_fcff']) for r in rows if r['year']<=2036]
    stub=D((date(2026,12,31)-date.fromisoformat(d['valuation_date'])).days)/365
    for r in cash:
        r['t_years']=stub+r['year']-2026;r['discount_factor']=(1+wacc)**(-r['t_years']);r['pv']=r['fcff']*r['discount_factor']
    tv=first_cash/(wacc-g);pv_exp=sum(x['pv'] for x in cash);pv_tv=tv*cash[-1]['discount_factor'];value=pv_exp+pv_tv
    terminal=dict(year=2037,nopat_next=r37['nopat'],g=g,new_capital_return=new_return,
      reinvestment_rate=g/new_return,net_reinvestment_next=r37['net_reinvestment'],fcff_next=first_cash,
      last_explicit_reinvestment=r36['net_reinvestment'],last_reinvestment_required=(r37['nopat']-r36['nopat'])/new_return,
      year_after_nopat=r38['nopat'],year_after_fcff=r38['enterprise_fcff'],tv_at_2036_end=tv,pv_tv=pv_tv,
      pv_explicit=pv_exp,operating_asset_value=value,terminal_share=pv_tv/value,
      method='详细资源与余额法连续进入2037，g/r仅为稳态等价复算，不再额外扣一次g/r净投入。')
    sensitivity=[]
    for delta in ['-.01','-.005','0','.005','.01']:
        k=wacc+D(delta)
        for gg in ['.01','.02','.03']:
            sg=D(gg);next_np=r36['nopat']*(1+sg)
            # Last-year bridge funds first stable-year growth, not just the later terminal years.
            required_last=r36['nopat']*sg/new_return
            last_cf=r36['enterprise_fcff']+r36['net_reinvestment']-required_last
            pv=sum((last_cf if q['year']==2036 else q['fcff'])*(1+k)**(-q['t_years']) for q in cash)
            fc=next_np*(1-sg/new_return);term=fc/(k-sg)*(1+k)**(-cash[-1]['t_years'])
            sensitivity.append(dict(wacc=k,g=sg,last_explicit_fcff=last_cf,terminal_first_nopat=next_np,
              terminal_first_fcff=fc,pv_explicit=pv,pv_terminal=term,operating_asset_value=pv+term))
    # A diagnostic, not a second accepted forecast. No permanent excess return on new capital.
    neutral_last=r36['nopat']*g/wacc;neutral_fc=r37['nopat']*(1-g/wacc)
    neutral_exp=pv_exp+(r36['net_reinvestment']-neutral_last)*cash[-1]['discount_factor']
    neutral_value=neutral_exp+neutral_fc/(wacc-g)*cash[-1]['discount_factor']
    return dict(identity=d['identity'],input_sha256=sha(HERE/'inputs.json'),formula_sha256=sha(HERE/'build.py'),
      source_sha256={k:s['sha256'] for k,s in d['sources'].items()},scope=d['scope'],
      original_cash_sequence=e['future_cash_sequence'],transition=rows[:5],stable_detail=rows[5:],groups=groups,
      balances=balances,payroll=payroll,capital=capital,capital_cost=dict(rf=v('rf'),erp=v('erp'),asset_beta=bu,
        equity_beta=bl,debt_cost=kd,tax_shield=v('debt_tax_shield'),debt_weight=dw,equity_weight=ew,
        cost_of_equity=ke,wacc=wacc,stable_wacc=wacc,why_same='低杠杆与工业控制/硬件需求风险不因进入稳定期自动消失；不额外下降WACC。'),
      discount_stub=stub,discount_schedule=cash,terminal=terminal,sensitivity=sensitivity,
      no_permanent_incremental_excess_return_diagnostic=dict(new_return=wacc,operating_asset_value=neutral_value,difference=neutral_value-value,
       warning='固定存量利润，扩大未来净投入以降低新增回报；是终值条件诊断，不是完整竞争压力路径。'),
      ordinary_equity_value=None,per_share_value=None,price_comparison=None)
def main():
    d=loadjson(HERE/'inputs.json')
    for k,s in d['sources'].items():assert sha(ROOT/s['path'])==s['sha256'],('来源改变须先审核',k)
    src=lambda k:loadjson(ROOT/d['sources'][k]['path'])
    m=calculate(d,src('core'),src('enterprise'),src('enterprise_inputs'));write('模型.json',m)
    for n,k in [('过渡经营与FCFF.csv','transition'),('五组过渡.csv','groups'),('经营余额.csv','balances'),('薪酬滚动.csv','payroll'),('资本滚动.csv','capital'),('逐期折现.csv','discount_schedule'),('敏感性.csv','sensitivity')]:csvout(n,m[k])
    csvout('稳定期展开.csv',m['stable_detail']);csvout('终值.csv',[m['terminal']]);csvout('资本成本.csv',[m['capital_cost']])
    from report import render
    render(d,m,HERE)
    print('经营资产价值（百万元）',round(m['terminal']['operating_asset_value'],4),'WACC',m['capital_cost']['wacc'])
if __name__=='__main__':main()
