"""Merge-ready chapter and audit appendices, all values linked to the same model."""
from decimal import Decimal as D
import csv,json

def render(inp,m,h):
    f=lambda x:f'{D(x):,.2f}';pct=lambda x:f'{D(x)*100:.2f}%'
    base=m['scenarios']['base'];q=base['equity_bridge'];t=base['valuation_cash']['terminal'];st=base['valuation_cash']['stable_first'];br=m['asof_bridge'];mkt=m['multiples'];rev=m['price_condition']
    summary=[]
    for key in ['stress','base','improve']:
        s=m['scenarios'][key];e=s['equity_bridge'];v=s['valuation_cash']['terminal'];r=s['core']['annual'][-1];tr=s['dcf']['transition'][-1]
        summary.append('|'+s['label']+'|'+'|'.join([f(r['revenue']),pct(r['core_margin']),pct(tr['core_margin']),pct(s['valuation_cash']['stable_first']['new_return']),f(v['operating_value']),f(e['ordinary_equity_value']),f(e['per_share']),pct(e['relative_gap'])])+'|')
    text=[
'# 第八章　预测与估值：增长能留下多少现金，价格又要求什么',
'',
f'**本章判断：柏楚值得长期跟踪，但2026年11月12日含权收盘价96.20元，要求的增长兑现明显高于本章基准。** 以五组经营框架连接收入、利润、占款和资本投入，基准普通股候选价值为**{f(q["per_share"])}元／股**，相对同日价格低{pct(-D(q["relative_gap"]))}；压力和改善分别为{f(m["scenarios"]["stress"]["equity_bridge"]["per_share"])}元、{f(m["scenarios"]["improve"]["equity_bridge"]["per_share"])}元。该百分比是条件价值相对价格的差额，不是预测股价跌幅；三条情景不赋概率，也不是价值的绝对上下界。改善路径仍低于市价，说明当前价格检验的重点是新增长规模能否在承担服务、研发和资本成本后兑现，而非只证明产品技术领先。',
'',
'## 8.1　历史证据支持增长，也要求支付结构变化的成本',
'',
'成员一找到的工艺库、模块复用与买方跨年采购，为成熟切割业务的延续提供了依据；同一买方仍有其他控制平台可选，非排他开发、产品升级和返利变化又说明，采购增加可以来自设备景气、规格组合或让利。成员二的历史锚点显示，2024—2025年控制系统销售量增加约6.67%，硬件组增加约61.81%，不能由此直接认定同订单配套率或续购率提高。预测因此保留平面、管材、三维、其他主营和其他业务五组，不制造未披露的量价拆分。[S1][S2]',
'',
'2026年前三季合并收入1,879.57百万元已披露；分组季度收入、成本尚不足以直接重建。全年五组起点采用半年报权重分配第三季收入和成本，再接第四季条件估计：两者分别按收入、成本权重分配，不把无法解释的差额填入其他主营。第四季合并毛利率采用最新第三季约70.76%的尺度，拒绝沿用旧全年目标所隐含的90.19%第四季毛利率。全年收入估计2,545.17百万元、合并毛利率72.35%、核心EBIT 1,085.49百万元。核心EBIT排除金融损益和经营支持，并保留信用损失与股权薪酬经济费用。[S3]',
'',
'基准2027年五组收入增速依次为7%、14%、16%、20%、5%，2031年降至3%、7%、8%、10%、3%。成熟平面增量先放缓，管材和三维仍扩展应用，其他主营增长更快却保持较低毛利。对新业务更快增长的押注，并不等于它能恢复老业务的利润率。销售、管理及研发剔D&A后的预算分别增长13%、8%、12%起步，后续逐步降速；研发继续费用化，项目研发预算属于公司费用的子集，不能再作为资本支出全额扣一次。',
'',
'**表8-1　基准经营增长与现金兑现**（人民币百万元，2027—2031均为预测）',
'',
'| 年份 | 收入 | 毛利率 | 核心EBIT | 经常经营支持 | 全范围NOPAT① | 净再投资② | 估值FCFF② |',
'|---|---:|---:|---:|---:|---:|---:|---:|'
]
    for i,r in enumerate(base['core']['annual']):
        er=base['enterprise']['adjustment_bridge'][i+1];cf=base['valuation_cash']['cash_schedule'][i+1];tax=D(r['tax_rate']);np=D(r['nopat'])+(D(er['gross_support'])-D(er['bank_fee']))*(1-tax)
        investment=np-D(cf['dcf_fcff'])
        text.append('|'+str(r['year'])+'|'+'|'.join([f(r['revenue']),pct(r['gross_margin']),f(r['core_ebit']),f(er['gross_support']),f(np),f(investment),f(cf['dcf_fcff'])])+'|')
    text += ['',
'①NOPAT为包括经常经营支持、扣银行手续费并按无利息抵扣税口径计算的合并税后经营利润。②已包含必要经营现金余额增加；净再投资含资本与租赁资源新增、D&A抵减和全部已纳入经营余额差分。来源：半年报、三季报及历史锚点；计算见逐年经营、企业现金及折现底表。',
'',
'## 8.2　利润变现金：项目、回款和经营支持各处理一次',
'',
'2026年末预测应付薪酬为211.92百万元，2027年由期初负债、当年计提和年末负债共同决定付款，FCFF只使用负债净变动。应收采用净额期末余额代理，信用损失留在利润中；没有完整核销台账，不机械加回。合同折扣已经冲减收入，负债只通过其余额变化影响现金，不再次扣收入。',
'',
'既定项目计划的资本部分合计698.83百万元；扣除2026年条件分配后，剩余约691.40百万元在2027—2028年按55%／45%安排付款，2028年末投产、2029年起折旧。该付款时点是研究安排，批准预算不等同全部已签不可撤销合同。半年报已披露募资置换项目薪酬23.94百万元，却不足以证明剩余建设付款会自动随需求下降。三条情景都保留同一项目预算执行路径；项目外扩张按各情景资本效率重算，维护和租赁替换仍需支付。[S4]',
'',
'政府支持不能直接等于“其他收益”或“收到的税费返还”。2025年政府补助减已列非经常补助，识别经常剩余96.00百万元；2026上半年为59.54百万元，均未被认定为精确的软件退税税基。相对前三组适用业务规模，两期强度平均约5.52%，用于前五年基准代理；制造业进项抵减2027年后退出，个税手续费随薪酬预算，其他一次性补助不永续。支持按经营税率处理所得税，并将应收变化扣一次。[S1][S2]',
'',
'**表8-2　估值后首段与2027年现金桥**（人民币百万元）','',
'| 项目 | 2026-11-12收盘后至年末 | 2027全年 |','|---|---:|---:|'
]
    e26=base['enterprise']['adjustment_bridge'][0];e27=base['enterprise']['adjustment_bridge'][1];cf26,cf27=base['valuation_cash']['cash_schedule'][:2]
    vals=[('原核心条件FCFF',e26['original_core_fcff'],e27['original_core_fcff']),('＋经营支持净现金',e26['support_net_cash'],e27['support_net_cash']),('－新增纳入经营净余额ΔU',e26['delta_u'],e27['delta_u']),('＋其他经营必要调整',e26['other_necessary_adjustment'],e27['other_necessary_adjustment']),('＝此前企业FCFF',e26['enterprise_fcff'],e27['enterprise_fcff']),('－必要经营现金增加',cf26['delta_operating_cash'],cf27['delta_operating_cash']),('－估值日前净所得税余额结清',cf26['opening_tax_settlement'],cf27['opening_tax_settlement']),('＝本章估值现金',cf26['dcf_fcff'],cf27['dcf_fcff'])]
    for label,x,y in vals:text.append(f'| {label} | {f(x)} | {f(y)} |')
    text += ['',
'ΔU为负表示释放现金。116.02仍是原核心口径；132.10仍是前轮补齐支持与U后的企业口径。本章另补必要经营现金的未来增加，以及估值日前已应计、估值后结清的净所得税代理，故首段改为125.20，不为维持旧数调整参数。净税款6.89百万元由9月底应交税费扣已纳入NWC的税种并抵预缴税推算，不是已披露精确税种明细。',
'',
'必要经营现金取30天的成本、销管研剔D&A预算，估值日为113.74百万元；含股权薪酬的经济费用预算使这一储备略偏保守。起点从金融资产中扣除，以后余额增加再扣FCFF，避免增长免费使用现金。资本预算按可回收VAT之外的净资源成本处理，VAT暂挂仍通过余额滚动；若实际预算为含税付款，应同时改资本、折旧及VAT桥。2025年经营现金调节尚有35.70百万元范围差，本章没有将其作为预测补差。',
'',
'## 8.3　过渡期与终值：长期回报须由竞争证据承担',
'',
'采用2032—2036年五年过渡：前四年完成结构正常化，第五年在同一条件下滚动，2037年为稳定首年。平面、管材、三维、其他主营和其他业务的稳定毛利率分别为73%、74%、70%、41%、50%；2035起五组同为名义2%增长，避免组合继续向低毛利业务漂移却称已经稳定。销／管／研费用率稳定为7%／7.5%／16.5%，现金税率升至混合20%。',
'',
'基准支持强度由5.52%降至适用三组收入4%，并形成20天期末支持应收；这相当于历史识别强度保留约72.52%，承认政策、软件适用范围和其他经常项目的持续性会收窄。软件即征即退制度长期存在，为保留部分支持提供依据，不能证明全部补助永远持续。稳定NOPAT已包括这份支持，不另加第二份支持价值。',
'',
'非租赁净资源／收入从2031年的约0.364升至0.8，给制造、试验、交付和设施增加资本余量；这是研究资本强度条件，尚非已批准的新增预算。维护按正常化D&A、租赁按资源替换加增长计入一次。2036年FCFF回升来自额外补足资本强度的投入结束，而非突然改善利润；若新业务仍持续加重资源需求，应延长投入期。',
'',
f'原资源范围的稳定新增回报29.40%，在补入必要经营现金后为**{pct(st["new_return"])}**，仍明显高于WACC。这是本模型承担的长期竞争条件，不是已证实的永久优势。它由稳定利润增量／上年净再投资推导，既不是历史平均ROIC，也不是项目计划IRR。2036年净投入支持2037增长，2037年净投入支持2038；g／新增回报仅作详细投入的等价核对。基准稳定首年NOPAT {f(st["nopat"])}，净再投资{f(st["net_reinvestment"])}，FCFF **{f(st["fcff"])}**百万元。',
'',
'人民币名义WACC独立计算为8.4326%：Rf 1.5965%取截止日前可核对的十年人民币国债报价，中国ERP 5.14%和经营资产beta 1.33取2026年1月研究资料；权益beta再杠杆至1.331132，目标债务占比0.1%、税前kd 2.9965%、抵税率15%。ERP和行业beta有陈旧性及跨市场迁移局限，不称同日精确估计；不因进入稳定期自动降低风险。资本成本来源及推导放附录。[S8]',
'',
f'原范围基准经营资产价值140.37亿元，减必要经营现金后续增量现值{f(t["pv_minimum_cash_growth"])}百万元和估值日前净税余额结清现值{f(t["pv_opening_tax_settlement"])}百万元，得到**{f(D(t["operating_value"])/100)}亿元**。其中显性现金现值{f(D(t["pv_explicit"])/100)}亿元、终值现值{f(D(t["pv_terminal"])/100)}亿元，终值占{pct(t["terminal_share"])}。2026仅折现估值后49天现金，2036年末终值与当年现金同日折回，2037不再单列第二笔现值。',
'',
'## 8.4　从经营资产到同日含权普通股',
'',
f'9月底货币资金2,134.54百万元、交易性金融资产3,596.03百万元。先排除0.0046百万元受限ETC保证金，再将10月1日至11月12日经营现金、非现金薪酬、金融收款、购建、租赁付款和利息分别滚动；估值日液态资产合计估计**{f(br["liquid_pool_cutoff"])}百万元**，其中现金及等价物{f(br["cash_equiv_cutoff"])}百万元。未披露的组合净交易、重估和汇兑暂持不变；这段估计不是把FCFF直接加到现金。[S3]',
'',
'募集账户和现金管理产品已经包含在上述合并资产内，不另加一次；项目支出已经进入预测，也不因其拟由募集资金支付就在权益桥再扣一次。用途受限影响资金可分配时点，但不自动构成第三方债权。其他金融及长期股权资产采用9月底净账面80%的估值代理，非经营其他净应收取90%；不将账面值改名为已核实公允价值。',
'',
'**表8-3　基准普通股权益桥**（人民币百万元）','',
'| 项目 | 加／减 | 理由 |','|---|---:|---|',
f'| 补齐后经营资产 | {f(q["operating_value"])} | 已扣未来必要现金增加及既有税款结清 |',
f'| 超额现金及交易金融资产 | ＋{f(q["excess_liquid_assets"])} | 液态资产减起始必要经营现金 |',
f'| 非流动金融及长期股权资产 | ＋{f(q["illiquid_financial_assets"])} | 9月底净账面80%代理 |',
f'| 非经营其他净应收 | ＋{f(q["financial_other_receivable"])} | 已从经营占款剔除，90%回收代理 |',
f'| 短期融资 | −{f(q["short_debt"])} | 已贴现但未终止确认票据融资 |',
f'| 租赁融资 | −{f(q["lease_debt"])} | 9月底余额加新增资源、减本金付款 |',
f'| 背书未终止确认票据 | −{f(q["endorsed_bill_financing"])} | 其他流动负债扣已入NWC的待转VAT之代理 |',
f'| 少数股东权益 | −{f(q["nci_value_proxy"])} | 盈利资本化与账面滚动较高者，非实体公允价 |',
f'| 估值日前已提供服务对应的未结算员工权利估值代理 | −{f(q["employee_past_service_claims"])} | 仅估值日前服务对应部分的期权型代理 |',
f'| 已宣告股利／含权受领权 | −{f(q["declared_dividend_deduction"])}／＋{f(q["cum_dividend_right_addback"])} | 同日PV相抵，保留含权比较 |',
f'| 普通股价值 | **{f(q["ordinary_equity_value"])}** | 除以405.984426百万股 |',
f'| 每股价值 | **{f(q["per_share"])}元** | 相对96.20元：{pct(q["relative_gap"])} |',
'',
'新增427,083股于10月28日完成登记，认购款19.06百万元已在9月底收讫，不在10月再加；估值日股数采用405,984,426股。登记公告中EPS 2.27与三季报2.72冲突，本章不用该EPS，直接以归母净利和匹配股数重算。员工未结算权利按估值日前已提供服务比例作估值代理，不等于法律上已归属。未来服务的股份支付经济费用继续留在费用预算；缺逐批服务与失效资料的分拆保留代理身份，不再全额稀释并重复扣期权价值。[S5][S7]',
'',
'11月10日已公告每股0.582元，11月13日登记、16日派发。11月12日未复权收盘96.20元仍含该权利，因此桥中扣已宣告应付股利后，加回同一受领权现值；不拿除息后的股价与含权价值比较，也不把股息另加到已含现金的权益总值上。[S6]',
'',
'## 8.5　三条经营世界与价格条件检验',
'',
'压力：客户在替代平台之间重选，扣返净价下降，服务及研发刚性更强，回款变慢、库存更重。2027—2031应收代理由65升至75天，库存先250天，项目外资本效率降为2；经常支持强度保留基准85%、形成45天应收。稳定各组毛利降至65%／65%／60%／33%／43%，销管研率7.8%／8.2%／18%，净资源／收入升至1.1，同时打击存量利润和新增回报。',
'',
'改善：同规格净价与订单复购改善，新工序验收更顺、物料复用提高；2027五组增长10%／18%／20%／25%／5%，销售和研发绝对投入仍增加。应收逐步降至45天、库存180天，项目外资本效率3.5；稳定毛利77%／79%／76%／46%／54%，销管研率6.5%／6.5%／15%，净资源／收入0.65。它要求订单、验收、净价及真实回款共同验证，不能仅凭出货或新品发布成立。',
'',
'**表8-4　三情景经营与普通股价值**（金额百万元；均共用2026条件起点）','',
'| 情景 | 2031收入 | 2031核心率 | 稳定核心率 | 稳定新增回报① | 经营价值① | 普通股价值 | 元／股 | 相对市价 |',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|',*summary,
'',
'①已补齐必要经营现金。三情景WACC均8.4326%、g均2%，差异来自经营与投入；不是概率区间。压力2035年现金为负，反映弱利润下仍支付资源投入，不将负现金抹平。改善的长期新增回报更高，必须有更强竞争证据，不能把它当成通常可达的上界。',
'',
'![图8-1 三条经营情景的完整年度FCFF](图表/图8-1_企业现金路径.png)',
'',
'图8-1｜三条路径承担同一批准项目预算，2027—2028支付和2032—2035资本强度正常化压低可用现金；2036回升对应补足阶段结束。2026剩余期间不与完整年度连线。单位百万元。来源：本章同版模型，均为预测，无概率或统计置信区间。',
'',
f'**价格条件检验。** 固定基准毛利、项目预算、资本效率、周转、终值端点及WACC/g，给2027—2031五组年度增长统一增加δ，并在2032—2034按60%／30%／10%退去；费用预算按收入规模的0.8弹性增加，资本、支持、占款和现金全部重算。研究区间δ=0至15个百分点内，每股值从{f(rev["grid"][0]["per_share"])}升至{f(rev["grid"][3]["per_share"])}元，仍未达到96.20元。',
'',
f'数值延伸得到δ约**{D(rev["root_delta"])*100:.2f}个百分点**才回代至96.20元：2027收入需{f(D(rev["revenue_2027"])/100)}亿元、增长{pct(rev["growth_2027"]) }，2031收入需约**{f(D(rev["revenue_2031"])/100)}亿元**，约为基准的{D(rev["revenue_2031"])/D(base["core"]["annual"][-1]["revenue"]):.2f}倍。此根超出本章研究区间，而且假定更大规模仍能按既定毛利、周转和资本效率实现；它是支持现价的一种条件要求，不是市场唯一隐含预期。',
'',
'![图8-2 普通股候选价值与同日含权价格](图表/图8-2_价值与价格.png)',
'',
'图8-2｜三条经营情景均低于同日96.20元，改善也需要更高的长期回报。单位元／股；价格为2026-11-12未复权含权收盘，价值按同权405,984,426股。来源：同日历史行情原行、登记及分红公告、本章模型。',
'',
'**表8-5　基准每股价值的WACC—g敏感性**（元／股）','',
'| WACC＼g | 1% | 2% | 3% |','|---|---:|---:|---:|'
]
    for i in range(0,len(m['sensitivity']),3):
        row=m['sensitivity'][i:i+3];text.append('|'+pct(row[0]['wacc'])+'|'+'|'.join(f(x['per_share']) for x in row)+'|')
    text += ['',
'改变g时同步重算末年支持稳定首年增长的投入和终值首年现金，固定稳定新增回报及其他桥接输入。此表是局部条件测试，不是完整经营情景。',
'',
'## 8.6　倍数核对、反方与跟踪判断',
'',
'**表8-6　同日价格对应的估值倍数**','',
'| 指标 | 倍数 | 匹配期间与分母 |','|---|---:|---|'
]
    for row in mkt['rows']:
        val='不适用' if row['value'] is None else f(row['value'])+'×'
        text.append('|'+row['metric']+'|'+val+'|'+row['period']+'|')
    text += ['',
f'TTM归母净利为{f(mkt["ttm_parent_profit"])}百万元，来自2025全年减2025前三季加2026前三季，不用历史EPS直接乘现股数。前瞻归母利润另从经营利润加入金融组合收益、扣融资利息与少数损益，所得税费用暂按现金税率近似；未预测金融资产公允价值上涨或一次性补助。基准2026、2027归母盈利分别为{f(base["parent_earnings"][0]["parent_profit"])}、{f(base["parent_earnings"][1]["parent_profit"])}百万元，后者下降{pct(-D(mkt["growth_2027"]))}，故一年PEG不适用。2026实绩中的金融公允收益和一次性补助未延伸到2027，归母增长因此慢于核心经营。五年PEG采用2026E PE÷2026E—2031E EPS CAGR百分点：{D(mkt["rows"][1]["value"]):.4f}÷{D(mkt["eps_cagr_2026_2031"])*100:.5f}＝{D(mkt["rows"][8]["value"]):.4f}，显示16.50。固定股数下EPS与归母CAGR相同；基期匹配不代表PEG能替代经营预测。FTM以剩余49天利润加2027年316天平滑利润，和2027年度PE分别命名。',
'',
'EV剔除本章非经营净资产并加回匹配债务及其他权利，核心EBIT剔除金融与支持；EV中包含的支持价值没有在分母加回，因此该倍数不直接对标标准软件EBIT倍数。已有同窗同业资料可用汇川作工控客户切换、锐科作激光器景气、大族作设备订单对照，但缺独立业务范围及同口径完整倍数，不拼接日期形成精确排名。',
'',
f'最强反方是：柏楚的高利润可以长期来自工艺积累、客户验证和费用化研发，资本分母较小未必代表投入不足；新应用若复制成功，本章可能低估规模。对此，本章保留改善路径，却不把采购增长自动当作高净价留用。只把基准长期新增回报降至WACC、保留存量利润并补足投入，每股条件值约{f(m["no_incremental_excess_return"]["per_share"])}元。此项只诊断新增投入回报下降的影响，不替代完整压力情景；后者同时降低存量利润并改变费用、周转和投入。决定结论的证据，是客户在替代可用时仍以可持续净价采购，而非单一历史ROIC。',
'',
'建议持续跟踪三组可区分解释的指标：（1）同OEM同机型的重新选型、扣返净价、调试和质保成本，判断留用是否靠让利；（2）新工序验收与复购、分组毛利、库存龄及应收账龄，判断收入扩张是否沉淀现金；（3）项目付款、转固与资源利用、软件支持资格和申报收款，判断投入与支持是否持续。年度和后续定期披露是验证窗口，具体客户验收没有可靠日期时不编造催化时间。',
'',
'催化剂有经营与信息两类：新工序批量验收、复购和项目投产会改变收入与现金；2026年报及后续定期披露若验证分组毛利、费用和回款，会改变预测可信度。两者均不保证短期股价上涨。2027以后，应收代理持续超过65天或库存接近250天，应向压力路径调整；只有接近45天应收、180天库存且净价与毛利同时改善，才有理由改用改善路径的参数，不能据单期去库自动改判。指标按完整年度或匹配TTM口径核对。',
'',
'**综合立场：保留长期跟踪价值，现有证据不足以支持同日价格具有基准安全边际。** 新业务若只提高低毛利收入、同时加重服务与占款，应下调利润和回报并延长过渡；若同规格留用、净价、回款与新增资源回报共同改善，再上修增长和资本效率。旧85.09元条件模型与旧冻结92.76元模型分别列作版本对照，不进入新版压力—改善区间。',
'',
'### 本章主要来源',
'',
'[S1] 柏楚电子2025年报，2026-04-10公开，p8、27—29、185—190、198—217、222—225、247—250；[年报](https://static.cninfo.com.cn/finalpage/2026-04-10/1225091045.PDF)。',
'[S2] 2026半年报，2026-08-18公开，p105、106、119—127、138—154、159、168—170；[半年报](https://static.cninfo.com.cn/finalpage/2026-08-18/1225477071.PDF)。成员一机制及成员二历史锚点用于研究推断，身份不变。',
'[S3] 2026三季报，2026-10-27公开，p1—2、5—12；[三季报](https://static.cninfo.com.cn/finalpage/2026-10-27/1225622322.PDF)。',
'[S4] 募投项目调整公告，2026-01-01公开，p12、14、19；半年募资专项报告，2026-08-18公开，p2—3、9—10、32—41；[专项报告](https://static.cninfo.com.cn/finalpage/2026-08-18/1225477139.PDF)。',
'[S5] 归属登记公告，2026-10-30公开，p5—7；[登记公告](https://static.cninfo.com.cn/finalpage/2026-10-30/1225643051.PDF)。',
'[S6] 权益分派实施公告，2026-11-10公开，p1—2；[分红公告](https://static.cninfo.com.cn/finalpage/2026-11-10/1225663640.PDF)。',
'[S7] 2026-09-24董事会公告p2—3及2026-09-30授予法律意见p6—9；员工价值为本章代理，参数及余量算术见附录。',
'[S8] 工行2026-11-11发布的11月10日十年国债1.5965%；Damodaran 2026年1月中国ERP及全球行业beta。原140.37亿元模型的来源说明独立保留，见本交付冻结输入及附录。',
'',
' '
]
    (h.parent/'第08章_替换稿.md').write_text('\n'.join(text)+'\n')
    html_version(h.parent/'第08章_替换稿.md',h.parent/'第08章_替换稿.html')

def html_version(source,target):
    import html,re
    def inline(s):
        s=html.escape(s)
        s=re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',r'<img alt="\1" src="\2">',s)
        s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',s)
        s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
        return s
    lines=source.read_text().splitlines();out=[];i=0
    while i<len(lines):
        row=lines[i]
        if not row.strip():i+=1;continue
        if row.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]);i+=1
            cells=lambda x:[inline(y.strip()) for y in x.strip('|').split('|')]
            out.append('<table><thead><tr>'+''.join('<th>'+c+'</th>' for c in cells(rows[0]))+'</tr></thead><tbody>')
            for r in rows[2:]:out.append('<tr>'+''.join('<td>'+c+'</td>' for c in cells(r))+'</tr>')
            out.append('</tbody></table>');continue
        if row.startswith('!['):
            end=i+1
            while end<len(lines) and not lines[end].strip():end+=1
            if end<len(lines) and lines[end].startswith('图8-'):
                out.append('<figure>'+inline(row)+'<figcaption>'+inline(lines[end])+'</figcaption></figure>');i=end+1;continue
        match=re.match(r'^(#{1,4}) (.*)',row)
        if match:
            level=len(match[1]);out.append(f'<h{level}>'+inline(match[2])+f'</h{level}>')
        else:out.append(('<p class="source">' if re.match(r'^\[S\d+\]',row) else '<p>')+inline(row)+'</p>')
        i+=1
    css='''@page{size:A4;margin:17mm 16mm 18mm}*{box-sizing:border-box}body{font-family:"Arial Unicode MS","Noto Sans CJK SC",sans-serif;color:#243747;background:#fff;max-width:1000px;margin:32px auto;padding:0 24px;font-size:15px;line-height:1.65}h1{font-size:25px;line-height:1.35;color:#173e61}h2{font-size:20px;color:#214f7b;margin-top:1.6em;break-after:avoid}h3{font-size:16px;break-after:avoid}p{margin:.72em 0}strong{color:#173e61}table{border-collapse:collapse;width:100%;font-size:11px;line-height:1.4;margin:12px 0 18px;font-variant-numeric:tabular-nums}th{background:#edf2f6;font-weight:600}td,th{border-bottom:1px solid #d8e0e6;padding:6px 5px;text-align:right}td:first-child,th:first-child{text-align:left}tr{break-inside:avoid}thead{display:table-header-group}img{display:block;width:100%;height:auto;margin:12px auto;break-inside:avoid}a{color:#245d87;text-decoration:none}@media print{body{max-width:none;margin:0;padding:0;font-size:10.5pt;line-height:1.48}h1{font-size:17pt}h2{font-size:13pt}h3{font-size:11pt}table{font-size:8pt;line-height:1.3}td,th{padding:4px 3px}img{max-height:84mm;object-fit:contain}figure{break-inside:avoid;margin:10px 0}figure img{margin:0}figcaption{font-size:9pt;line-height:1.4;margin-top:6px}p{orphans:3;widows:3;margin:.6em 0}p.source{font-size:9pt;line-height:1.3;margin:.3em 0}}'''
    target.write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>成员三移交｜预测与估值</title><style>'+css+'</style></head><body>'+''.join(out)+'</body></html>')


