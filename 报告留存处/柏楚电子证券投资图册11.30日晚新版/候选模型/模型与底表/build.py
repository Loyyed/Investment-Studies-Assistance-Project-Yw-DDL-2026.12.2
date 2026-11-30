"""One portable rebuild for the complete member-three candidate."""
from model import *

def main():
    inp=read(H/'inputs.json');m=build_all(inp);write('模型.json',m)
    annual=[];groups=[];cash=[];claims=[];earn=[];summary=[];params=[]
    for key,s in m['scenarios'].items():
        for r in s['core']['annual']+s['dcf']['transition']:
            annual.append({'scenario':s['label'],**r})
        for r in s['core']['groups']+s['dcf']['groups']:groups.append({'scenario':s['label'],**r})
        for r in s['valuation_cash']['cash_schedule']:cash.append({'scenario':s['label'],**r})
        claims.append({'scenario':s['label'],'employee_claim_label':inp['bridge_assumptions']['employee_claim_method']['label'],**{k:v for k,v in s['equity_bridge'].items() if k!='employee_details'}})
        for r in s['parent_earnings']:earn.append({'scenario':s['label'],**r})
        t=s['valuation_cash']['terminal'];q=s['equity_bridge'];ts=s['valuation_cash']['stable_first']
        summary.append(dict(scenario=s['label'],original_operating_value=t['operating_value_before_scope'],pv_minimum_cash_growth=t['pv_minimum_cash_growth'],pv_opening_tax=t['pv_opening_tax_settlement'],
          operating_value=t['operating_value'],pv_explicit=t['pv_explicit'],pv_terminal=t['pv_terminal'],terminal_share=t['terminal_share'],
          stable_nopat=ts['nopat'],stable_fcff=ts['fcff'],new_return_before_cash=s['dcf']['terminal']['new_capital_return'],new_return_after_cash=ts['new_return'],
          equity_value=q['ordinary_equity_value'],per_share=q['per_share'],relative_gap=q['relative_gap'],wacc=t['wacc'],g=t['g']))
        for k,v in s['adopted_core_assumptions'].items():params.append(dict(scenario=s['label'],block='2027—2031',parameter=k,value=str(v['value']),reason=v.get('reason','')))
        for k,v in s['adopted_dcf_assumptions'].items():params.append(dict(scenario=s['label'],block='过渡及稳定',parameter=k,value=str(v['value']),reason=v.get('reason','')))
    for n,rows in [('逐年经营.csv',annual),('五组收入成本.csv',groups),('企业现金及折现.csv',cash),('三情景权益桥.csv',claims),('归母盈利桥.csv',earn),('三情景估值.csv',summary),('采用参数.csv',params),('估值倍数.csv',m['multiples']['rows']),('价格条件网格.csv',m['price_condition']['grid']),('每股价值敏感性.csv',m['sensitivity'])]:table(n,rows)
    table('估值日前现金滚动.csv',[{'item':k,'amount':v} for k,v in m['asof_bridge'].items()])
    table('2026五组起点.csv',m['scenarios']['base']['core']['group_estimates_2026'])
    br=m['asof_bridge'];qb=m['scenarios']['base']['equity_bridge'];fact=lambda k:D(inp['facts'][k]['value'])
    positions=[
      dict(item='自由现金及等价物',sep30_disclosed=fact('cash_equiv'),cutoff_estimate=br['cash_equiv_cutoff'],adopted_value=br['cash_equiv_cutoff'],method='逐项现金滚动，非FCFF直接代替'),
      dict(item='交易性金融资产',sep30_disclosed=fact('trading_financial'),cutoff_estimate=br['trading_cutoff'],adopted_value=br['trading_cutoff'],method='缺组合清单，9月底账面不变代理'),
      dict(item='必要经营现金',sep30_disclosed=None,cutoff_estimate=br['minimum_operating_cash'],adopted_value=-br['minimum_operating_cash'],method='30天费用预算；未来增量另扣现金'),
      *[dict(item=label,sep30_disclosed=fact(key),cutoff_estimate=fact(key),adopted_value=fact(key)*D('.8'),method='期末净账面不变，再按80%价值代理') for key,label in [('long_equity','长期股权'),('other_equity','其他权益工具'),('other_noncurrent_financial','其他非流动金融')]],
      dict(item='非经营其他应收',sep30_disclosed=None,cutoff_estimate=br['nonoperating_other_ar_value_proxy']/D('.9'),adopted_value=br['nonoperating_other_ar_value_proxy'],method='H1范围净额分配代理，再90%回收'),
      dict(item='短期融资',sep30_disclosed=fact('short_debt'),cutoff_estimate=br['short_debt_cutoff'],adopted_value=-br['short_debt_cutoff'],method='未终止确认贴现融资；持余额条件'),
      dict(item='租赁债务合计',sep30_disclosed=fact('lease_noncurrent')+fact('current_noncurrent_debt'),cutoff_estimate=br['lease_debt_cutoff'],adopted_value=-br['lease_debt_cutoff'],method='期初加新租赁、减本金'),
      dict(item='背书融资',sep30_disclosed=None,cutoff_estimate=br['financial_endorsement_proxy'],adopted_value=-br['financial_endorsement_proxy'],method='总其他流动负债扣已入NWC的待转VAT'),
      dict(item='少数股东',sep30_disclosed=fact('nci_book'),cutoff_estimate=br['nci_book_cutoff'],adopted_value=-qb['nci_value_proxy'],method='账面为参考；价值取盈利资本化代理与账面较高者'),
      dict(item='应付普通股股息',sep30_disclosed=fact('dividend_payable_sep'),cutoff_estimate=fact('declared_dividend'),adopted_value=D(0),method='负债与同权受领权PV相抵，净额零有明确权利依据')]
    table('权益桥资产期初期末.csv',positions)

    # Complete independent schedules for reviewers.
    table('营运及资本余额.csv',[{'scenario':s['label'],'block':block,**r} for s in m['scenarios'].values() for block,rows in [('2027—2031营运',s['core']['balances']),('过渡营运',s['dcf']['balances']),('2027—2031资本',s['core']['capital']),('过渡资本',s['dcf']['capital'])] for r in rows])
    print('候选三情景：')
    for r in summary:print(r['scenario'],'经营资产',round(r['operating_value'],2),'普通股/股',round(r['per_share'],4),'稳态新增回报',round(r['new_return_after_cash']*100,2))
    print('price condition',m['price_condition'].get('root_delta'),m['price_condition'].get('forward_price'))
    print('multiples',[(r['metric'],None if r['value'] is None else round(r['value'],3)) for r in m['multiples']['rows']])
    if (H/'report.py').exists():
        from report import render
        render(inp,m,H)
if __name__=='__main__':main()
