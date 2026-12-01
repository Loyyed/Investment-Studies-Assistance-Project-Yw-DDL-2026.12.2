from pathlib import Path
import re,json,csv,html,shutil,os,subprocess,sys,hashlib
import mistune
from decimal import Decimal as D
H=Path(__file__).parent;NAME=H.name.removesuffix('_LaTeX');Q=H.parent/(NAME+'_审校');R=H.parents[1];SRC=Q/'研究源稿.md'
text=SRC.read_text(encoding='utf8');rawchap=re.split(r'<a id="ch\d{2}"></a>',text)[1:];rawchap[-1]=rawchap[-1].split('## 新候选主要来源')[0]
titles=['公司业务与加工价值','采购、交付与商业模式','收入结构与增长来源','历史经营与盈利质量','产品组合、成本与利润空间','现金创造与资本需求','竞争优势及其经济兑现','从历史到预测的经营约束','经营预测与自由现金流','估值与价格要求','投资判断与关键风险']
outline=['加工质量、节拍及整机交付决定产品价值。','合同履约和扣返净价连接收入、成本及收款。','平面提供盈利基座，管材和其他提供更多新增毛利。','压力期、恢复期与利润归属分别解释七年表现。','规模增长覆盖毛利率下降，组合和组内变化需分开。','收现、占款及资本付款共同决定现金可持续性。','工艺复用的优势须经过客户重选与费用资本后回报检验。','增长必须同时承担配套费用、营运资金和资本需求。','按分组经营与资产余额推导自由现金流。','在同权窗口比较经营价值、权益桥与历史价格。','有长期跟踪价值，同日价格尚缺基准安全边际。']
(Q/'正式提纲与逐节判断.md').write_text('# 正式稿论证结构\n\n投资摘要→加工价值→客户选择→经营收益→现金及资本→条件估值→可观察改判依据。\n\n'+'\n'.join(f'{j+1}. {t}：{v}' for j,(t,v) in enumerate(zip(titles,outline))),encoding='utf8')
# 保留研究命题和数字，来源及过程映射在审校目录
replacements={'本候选':'本估值','候选模型':'条件模型','基准候选':'基准情景','压力候选':'压力情景','改善候选':'改善情景','候选路径':'测试路径','候选价值':'条件价值','沿图看各部件怎样共同交付一个工件。':'各部件共同完成工件交付。','图中四个时点应分别阅读。':'订单、履约、收入与回款分属不同时间。','切换两期，看利润怎样调节为经营现金流。':'两期现金桥反映不同的营运资金变化。','这张桥应看两项增量各来自哪里。':'现金余量增加来自经营收现和购建付款两方面。','来源同上及成员二第05章图注与核验，原数来自B04。':''}
def clean(s):
 s=re.sub(r'<a[^>]*></a>','',s);s=re.sub(r'<[^>]+>','',s)
 s=re.sub(r'\[([^\]]*)\]\(([^)]+)\)',lambda m:'' if re.match(r'^[EMSB]\d|^M\d',m[1]) or any(k in m[1] for k in ['CSV','取数','模型差异','计算','审阅','采用','原格']) else m[1],s)
 s=re.sub(r'\[(?:[EMSB]\d[^\]]*)\]','',s)
 s=re.sub(r'〔[^〕]*〕','',s)
 s=re.sub(r'(?:物理\s*)?p\d+(?:[—–\-/、，]\d+)*(?:\s*页)?','',s)
 s=re.sub(r'(?:\[?\bN1-C\b\]?|D1-B|D2-A)','',s)
 s=re.sub(r'\bB\d{2}\b','',s)
 for a,b in replacements.items():s=s.replace(a,b)
 s=s.replace('图中的两根柱','图7中的两根柱')
 s=s.replace('证据附件','详细资料').replace('我的判断是，','').replace('不编造催化时间','以实际披露安排核对催化时间')
 s=s.replace('N1-C','').replace('原输入及冻结公式不变','原经营与现金假设').replace('资本成本来源及推导放附录。','资本成本按经营资产风险和目标融资结构计算。').replace('按两年销售量原格复算','按两年披露销售量计算').replace('壹德方案沿已核原文和印刷页引用，官网未恢复本地 PDF，证据附件保留这一缺项。','壹德方案说明的是可选配置，实际采用仍须订单与验收记录。').replace('技术方案印刷 ，','技术方案，').replace('V1.6 ，','V1.6，')
 s=s.replace('成员三','').replace('成员四','').replace('成员一','').replace('成员二','')
 s=s.replace('本轮','').replace('现价','该历史价格').replace('同日市价','同日历史价')
 s=re.sub(r'\s*·\s*(?=。|$)','',s);s=re.sub(r'[ \t]+',' ',s)
 s=s.replace('2025 年报 、和给出这些产品和技术的功能。','公司年报披露了这些产品和技术的功能。').replace('年报 描述','年报描述')
 return s.strip(' ·')
chapters=[];images=[];mapping=[]
for j,raw in enumerate(rawchap,1):
 raw=re.sub(r'^\s*## .*?\n','',raw,count=1)
 blocks=[]
 for b in re.split(r'\n\s*\n',raw):
  b=b.strip()
  if not b:continue
  if b.startswith('!['):
   m=re.search(r'!\[(.*?)\]\((.*?)\)',b)
   if m:images.append({'n':len(images)+1,'chapter':j,'source':m[2],'title':m[1]});blocks.append('![FIG'+str(len(images))+'](figures/fig'+str(len(images)).zfill(2)+'.pdf)')
   continue
  if b.startswith(('<a','<div','*对象','对象：','图9-1｜','图10-1｜')):continue
  if any(k in b for k in ['已指定主模型','正式交付逐字节','共享2025年九项原数','冻结的成员二','未登记用户采纳','N1-C','D2-A','原话确认','已被本人批准']):
   # 只移出研究过程段落，经济假设表另保留
   if not b.startswith('|'):continue
  if b.startswith('**表'):continue
  if b.startswith('**这张图新增了'):b='工艺和接口经验影响整机厂适配选择，采购结果还受净价及替代方案影响。订单形成后，扣返毛利必须覆盖研发、服务和资金投入，才能转化为经济回报。'
  if b.startswith('**原图保留了'):b='沿用方案的理由需经过采购重选检验。宏石调整采购和8000A选配说明替代存在，新增订单还须覆盖成本、服务与资金投入。'
  b=clean(b)
  if '来源：' in b:b=b.split('来源：')[0]
  b=re.sub(r'年报[ 、，]*(?:和[ 、，]*)?(?=给出|分别|披露)','年报',b)
  b=b.replace('沿已核原文和印刷页引用，官网未恢复本地 PDF，证据附件保留这一缺项。','说明的是可选配置，实际采用仍须订单和验收记录。').replace('原图在文末保留，','').replace('预测及估值列为本地交付候选，','预测及估值采用明确的条件路径，').replace('对后续候选的要求','对后续预测的要求').replace('候选剩余项目','情景剩余项目')
  if b and not b.startswith(('对象：','[完整')):blocks.append(b)
 body='\n\n'.join(blocks)
 body=re.sub(r'\*\*原图保留了[^\n]*','沿用方案的理由需要经过客户重选检验。宏石调整采购和8000A选配表明替代存在，新增订单还须留下足够净收入，并覆盖成本、服务与资金投入。',body)
 body=body.replace('、和','').replace('第九章候选','第九章预测')
 body=re.sub(r'壹德方案沿已核原文.*?它们还需要','配置资料提供了可选方案的线索。它们还需要',body)

 # 相同经营问题内加小节，避免整章只有段落
 if '### ' not in body:
  pieces=body.split('\n\n');cuts={1:(0,'加工功能与产业链分工'),2:(0,'合同买方与履约关系'),3:(0,'盈利基座与增量贡献'),4:(0,'压力、恢复与归属'),5:(0,'规模、组合与组内毛利'),6:(0,'收现、营运占用与购建'),8:(0,'五组约束共同决定预测'),11:(0,'条件价值与改判依据')}
  if j in cuts:body='### '+cuts[j][1]+'\n\n'+body
 chapters.append(body);mapping.append({'source_chapter':j,'formal_chapter':j,'title':titles[j-1],'source_characters':len(raw),'formal_characters':len(body),'handling':'保留经营分析、金额、反证与收束；移出来源、编号和过程；图形重绘'})
# 安装责任属于采购交付，移至第二章，使加工结论紧接完整机制
installation=next(x for x in chapters[0].split('\n\n') if x.startswith('标准软件安装与整机交付'))
chapters[0]=chapters[0].replace(installation+'\n\n','')
parts=chapters[1].split('\n\n');parts.insert(2,installation);chapters[1]='\n\n'.join(parts)
chapters[8]='在完整预测年度，自由现金流从全范围税后经营利润出发，加回折旧摊销，扣资本投入、经营净营运资本增量及必要经营现金增量。估值起点税款清偿另按发生期间处理。\n\n'+chapters[8]
chapters[8]=chapters[8].replace('### 历史与2026起点',r'$\mathrm{FCFF}_t=\mathrm{NOPAT}_t+\mathrm{D\&A}_t-\mathrm{CapEx}_t-\Delta\mathrm{NWC}_t-\Delta\mathrm{Cash}_t$'+'\n\n### 历史与2026起点')
chapters[9]=chapters[9].replace('### 过渡与稳定期',r'$V_{\mathrm{op}}=\sum_t\frac{\mathrm{FCFF}_t}{(1+WACC)^t}+\frac{\mathrm{FCFF}_{2037}}{(WACC-g)(1+WACC)^{T}}$'+'\n\n### 过渡与稳定期')
# 治理属于经营与权利分析，正式稿以常规参考序号引用
chapters[3]=chapters[3].replace('2026年第三季度报告，2026-10-27公开，','[2]').replace('2025年年度报告，2026-04-10公开，','[1]')
# 基准定义仅在估值方法前一次交代
chapters[9]='本报告以分组收入、组内毛利、销管研、营运周转和资本投入构建压力、基准与改善三条条件路径。估值反映各条路径的现金与股权条件，不构成无条件目标价或买入评级。\n\n'+chapters[9]
summary='''## 投资摘要

柏楚电子的核心价值，在于把工艺软件、运动控制和传感反馈接到实际工件加工。整机厂采购的是可交付的加工效果，也会比较适配工作量、价格与售后责任。成熟切割业务积累了可复用能力，长期竞争价值要落实为扣返毛利能够覆盖研发、服务、营运占款及资本投入。

平面方案贡献2025年主营毛利的62.45%，是盈利基座。管材与其他场景合计贡献51.68%的新增主营毛利。硬件和新应用扩张扩大收入，也改变毛利组合、库存和服务负担。2025年主营毛利增加约3.05亿元，经营现金流增加约1.52亿元，购建付款减少进一步使简化现金余量增加约2.30亿元。

历史表现支持持续跟踪，但历史高利润率不能直接替代未来现金预测。基准路径预计2027—2031年收入由28.31亿元增至38.26亿元；项目付款、资源补足与必要现金影响兑现节奏。稳定新增回报约27.96%，仍高于资本成本，意味着估值已经承担了持续竞争优势条件。

在2026年11月12日上海收盘的同权窗口，压力、基准和改善情景价值分别为28.41、48.26和62.10元，均低于96.20元历史含权收盘价。基准每股34.30元经营价值加13.96元净权益桥形成48.26元。公司具有长期跟踪价值，该比较窗口尚不支持基准安全边际；净价、服务效率、回款和新增投入回报的共同改善才构成上修依据。

|核心指标|实际或条件值|期间与口径|
|---|---:|---|
|合并收入|2,195.63百万元|2025实际|
|经营现金流|1,104.32百万元|2025实际|
|收入|2,830.87百万元|2027基准预测|
|企业自由现金流|643.92百万元|2027基准预测|
|WACC / 长期增长|8.4326% / 2%|条件估值|
|压力 / 基准 / 改善|28.41 / 48.26 / 62.10元|2026-11-12同权价值|
|历史比较价格|96.20元|2026-11-12未复权含权|
'''
summary+='\n研究对象为上海证券交易所科创板人民币普通股（688188.SH），报价及报表币种均为人民币，采用中国企业会计准则。信息截止与估值基准为2026年11月12日上海收盘；2026前三季为实绩，全年含第四季度预测。\n'
refs='''## 主要参考资料

1. 上海柏楚电子科技股份有限公司：2019—2025年年度报告。
2. 上海柏楚电子科技股份有限公司：2026年半年度报告、第三季度报告。
3. 上海柏楚电子科技股份有限公司：2026年募投项目调整公告、半年度募集资金存放与使用专项报告。
4. 上海柏楚电子科技股份有限公司：2026年限制性股票归属登记、授予及相关法律意见文件，2026年权益分派实施公告。
5. 宏石激光：首次公开发行注册稿及交易所审核问询回复。嘉泰数控：公开转让说明书申报稿及挂牌问询回复。
6. 柏楚电子：FSCUT8000装机手册、FSWeld装机手册、产品与2026年上海光博会公开资料；维宏及壹德弘扬公开产品配置资料。
7. 财政部：《企业会计准则应用指南汇编2024》《企业会计准则解释第18号》。
8. 中国工商银行：2026年11月11日公布的11月10日国债报价；Aswath Damodaran：2026年1月国家风险溢价及行业风险参数资料。


'''
refs=re.sub(r'\n(?=\d+\.)','\n\n',refs)
# 图形：全部按纸面重绘，数据保留同版精度
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
font=Path('C:/Windows/Fonts/simsun.ttc')
if not font.exists():font=Path('C:/Windows/Fonts/simsun.ttc')
fm.fontManager.addfont(str(font));plt.rcParams.update({'font.family':fm.FontProperties(fname=str(font)).get_name(),'font.size':11,'axes.unicode_minus':False,'pdf.fonttype':42})
rows=list(csv.DictReader((H/'data/history.csv').open(encoding='utf-8-sig')));model=json.loads((H/'data/model.json').read_text(encoding='utf8'))
def val(b,y,k):return float(next(r['精确结果'] for r in rows if r['计算段']==b and r['数据期']==str(y) and r['项目']==k))/1e6
groups=['平面解决方案','管材解决方案','三维解决方案','其他'];colors=['#183f50','#658a98','#a7b7bd','#b9956e']
def bars(ax,labs,values):
 ax.barh(range(len(labs)),values,color=[colors[0] if v>=0 else colors[3] for v in values]);ax.set_yticks(range(len(labs)),labs);ax.invert_yaxis();ax.axvline(0,color='gray',lw=.6);ax.set_xlabel('人民币百万元');ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
def flow(ax,labels):
 ax.axis('off')
 for k,label in enumerate(labels):
  y=.85-k*.35;ax.text(.5,y,label,ha='center',va='center',bbox=dict(boxstyle='round,pad=.65',facecolor='#edf1f2',edgecolor='#597783'),fontsize=12)
  if k<len(labels)-1:ax.annotate('',xy=(.5,y-.25),xytext=(.5,y-.05),arrowprops=dict(arrowstyle='->',color='#333333'))
for image in images:
 n=image['n'];src=image['source'];fig,ax=plt.subplots(figsize=(7.5,2.3 if any(k in src for k in ['process','contract','moat','护城河']) else 2.8),layout='constrained');note=''
 if 'process' in src:flow(ax,['图纸与套料：材料利用和工艺安排','轨迹与传感反馈：速度、位置和间距','整机试切与验收：质量、节拍及稳定性'])
 elif 'contract' in src:flow(ax,['整机厂下单：规格、价格、服务和账期','供货与签收／软件交付或激活','收入扣返计量；收款按合同另行发生'])
 elif '护城河因果图' in src:flow(ax,['整机适配：工艺与接口经验减少重复工作','采购重选：宏石多平台、嘉泰净价与返利','持续订单：同机型留用与现金回报共同验证'])
 elif 'moat' in src:flow(ax,['工艺、接口及现场经验形成可复用能力','客户仍比较净价、配置与替代平台','扣返毛利覆盖费用、营运占用及资本投入'])
 elif 'structure' in src:
  y=2024 if '2024' in src else 2025;r=[val('B04',y,g+'·收入') for g in groups];gp=[r[k]-val('B04',y,g+'·成本') for k,g in enumerate(groups)];x=list(range(4));ax.bar([i-.18 for i in x],r,.36,label='主营收入',color=colors[1]);ax.bar([i+.18 for i in x],gp,.36,label='主营毛利',color=colors[0]);ax.set_xticks(x,['平面','管材','三维','其他']);ax.set_ylabel('人民币百万元');ax.legend();note=f'{y}年实际；集团主营四场景。'
 elif '场景毛利' in src:bars(ax,['平面','管材','三维','其他'],[val('B04','2024→2025',g+'·毛利变化') for g in groups]);note='2024→2025；增量贡献分母304.82418017百万元。'
 elif 'history' in src:
  for k,lab in [('营业收入','合并收入'),('合并净利润','合并净利润'),('经营现金流净额','经营现金流')]:ax.plot(range(2019,2026),[val('B01',y,k) for y in range(2019,2026)],marker='o',label=lab)
  ax.legend();ax.set_ylabel('人民币百万元');note='2019—2025年实际；各年度合并范围。'
 elif 'margin' in src:bars(ax,['场景权重变化','组内毛利变化'],[-1.38,-1.23]);ax.set_xlabel('百分点');note='2024→2025年主营毛利率中点分解，合计−2.61个百分点。'
 elif '金额中点' in src:bars(ax,['收入规模效应','毛利率效应'],[355.54,-50.72]);note='2024→2025；金额中点桥，合计304.82百万元。'
 elif 'cash202' in src:
  period='2021→2022' if '2022' in src else '2024→2025';ks=['合并净利润变化','存货调节变动','应收调节变动','应付调节变动','其他间接调节变化'];bars(ax,['净利润','存货调节','应收调节','应付调节','其他调节'],[val('B09',period,k) for k in ks]);note=period+'；同比调节增量，不与直接法重复相加。'
 elif 'liability' in src:bars(ax,['预提销售折扣','预收货款'],[114.10628420,18.28128111]);note='2025年末合同负债，集团合并；折扣占86.19%。'
 elif 'cashsurplus' in src:bars(ax,['2024简化余量','经营现金增量','购建付款减少','2025简化余量'],[839.22526873,151.87776456,78.01486921,1069.11790250]);note='2024→2025；CFO减购建，区别于估值FCFF。'
 elif '七年购建' in src:
  ax.plot(range(2019,2026),[val('B01',y,'购建长期资产付现')/val('B01',y,'营业收入')*100 for y in range(2019,2026)],marker='o',color=colors[0]);ax.set_ylabel('购建付现／合并收入（%）');note='2019—2025年实际；2025年1.60%，不能直接外推维护资本。'
 elif '企业现金路径' in src:
  for key in ['stress','base','improve']:
   z=model['scenarios'][key];cash=z['valuation_cash']['cash_schedule'][1:];ax.plot([r['year'] for r in cash],[float(r['dcf_fcff']) for r in cash],marker='o',label={'stress':'压力','base':'基准','improve':'改善'}[key])
  ax.legend();ax.set_ylabel('估值FCFF（百万元）');note='2027—2036完整年度预测；2026剩余49天另计，2037只入终值。'
 elif '价值与价格' in src:bars(ax,['压力情景','基准情景','改善情景','历史含权收盘'],[28.405467,48.257812,62.095096,96.20]);ax.set_xlabel('元／股');note='2026-11-12同权窗口；405.984426百万股。'
 elif '价差解释' in src:bars(ax,['经营价值','净权益桥','普通股价值','历史含权价格'],[34.297396,13.960416,48.257812,96.20]);ax.set_xlabel('元／股');note='2026-11-12；经营价值加净权益桥形成条件价值。'
 else:raise ValueError(src)
 ax.spines[['top','right']].set_visible(False);fig.savefig(H/'figures'/f'fig{n:02}.pdf');plt.close(fig);image['note']=note or '经营机制示意；作用幅度由实际工件、订单与交付验证。';image['handling']='同版数据或原机制重绘为矢量纸面图';image['label']=f'fig:{n}'
# 去掉旧图号；正式标题采用投资问题
for im in images:
 im['note']+=' 来源：'+('公司定期报告[1—2]，本报告模型计算。' if im['n']>=16 else '公司年报[1]、产品及买方披露[5—6]，本报告整理。' if im['n'] in [1,2,12,13] else '公司年度报告[1]，按披露原数计算。')
for im in images:im['title']=re.sub(r'^图\d+-\d+\s*','',im['title']).replace('成员一原图：','').replace('候选','条件')
# Markdown和LaTeX同源段落与表格
md='# 柏楚电子证券分析报告\n\n工艺积累、客户选择与现金回报\n\n688188.SH\n\n制作人：刘翔宇*（2026281050054）\n\n参与人：熊梓晗（2026281050053）；李辉阳（2026281050052）；邓家堃（2026281050207）；伊克兰·穆提拉（2026281050061）\n\n'+summary+'\n\n'
for j,b in enumerate(chapters,1):md+='## 第'+str(j)+'章 '+titles[j-1]+'\n\n'+b+'\n\n'
md+='\n'+refs
for im in images:md=md.replace(f'![FIG{im["n"]}](figures/fig{im["n"]:02}.pdf)',f'![{im["title"]}]({NAME}_LaTeX/figures/fig{im["n"]:02}.pdf)\n\n图{im["n"]} {im["note"]}')
(H.parent/(NAME+'.md')).write_text(md.rstrip()+'\n',encoding='utf8')
def esc(s):
 s=html.unescape(s);s=s.replace('−','-').replace('δ',r'$\delta$').replace('Δ',r'$\Delta$').replace('→',r'$\rightarrow$').replace('÷',r'$\div$').replace('×',r'$\times$').replace('≤',r'$\leq$').replace('≥',r'$\geq$').replace('①','(1)').replace('②','(2)').replace('③','(3)').replace('＼','／')
 for a,b in [('%',r'\%'),('&',r'\&'),('_',r'\_'),('#',r'\#')]:s=s.replace(a,b)
 s=re.sub(r'\*\*(.*?)\*\*',lambda m:'\\textbf{'+m[1]+'}',s);s=s.replace('**','');s=s.replace('图7',r'图\ref{fig:7}');return s
ast=mistune.create_markdown(renderer='ast',plugins=['table'])
# use rendered HTML for rich blocks, preserve paragraphs/headings/tables
from bs4 import BeautifulSoup as BS
def texblocks(body,j):
 chunks=[];tableindex=0
 for block in re.split(r'\n\s*\n',body):
  block=block.strip()
  if not block:continue
  if block.startswith('![FIG'):
   n=int(re.search(r'FIG(\d+)',block)[1]);im=images[n-1];chunks.append((r'\Needspace{27\baselineskip}' if n==16 else '')+r'\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figures/fig'+f'{n:02}'+r'.pdf}\caption{'+esc(im['title'])+r'}\label{fig:'+str(n)+r'}\par{\footnotesize '+esc(im['note'])+r'}\end{figure}');continue
  if block.startswith('$'):
   chunks.append(r'\begin{equation}'+block.strip('$').strip()+r'\end{equation}');continue
  if block.startswith('### '):chunks.append(r'\Needspace{5\baselineskip}\section{'+esc(block[4:])+r'}');continue
  if block.startswith('|'):
   rs=[[c.strip() for c in line.strip('|').split('|')] for line in block.splitlines() if line.startswith('|')];rs=[r for r in rs if not all(re.match(r'^[-: ]+$',c) for c in r)];tableindex+=1
   # wide numerical tables split into adjacent panels retaining key column
   indices=[list(range(len(rs[0])))] if len(rs[0])<=5 else [[0,*range(1,min(5,len(rs[0])))],[0,*range(5,len(rs[0]))]]
   for panel,ix in enumerate(indices,1):
    if len(ix)<2:continue
    widths=[.29]+[(.92-.29)/(len(ix)-1)]*(len(ix)-1)
    if len(ix)==2:widths=[.42,.52]
    numeric=[sum(bool(re.fullmatch(r'[+−\- 0-9,.%×]+',row[i].strip('*'))) for row in rs[1:])/max(1,len(rs)-1)>.7 for i in ix]
    spec=''.join(r'>{'+(r'\raggedleft' if numeric[k] else r'\raggedright')+r'\arraybackslash}p{'+str(round(w,3))+r'\linewidth}' for k,w in enumerate(widths))
    cap=titles[j-1] if j else '核心财务与估值概览'
    cap+='（来源：[1、5—6]及本报告整理）' if j==7 else '（来源：公司定期报告[1—2]及本报告模型）' if j>=9 or j==0 else '（来源：公司年报[1]及本报告计算）'
    chunks.append(r'\begingroup\small\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.25}\begin{longtable}{'+spec+'}\caption{'+cap+('（续项）' if panel>1 else '')+r'}\label{tab:'+str(j)+'-'+str(tableindex)+'-'+str(panel)+r'}\\\toprule '+' & '.join(esc(rs[0][i]) for i in ix)+r'\\\midrule\endfirsthead\toprule '+' & '.join(esc(rs[0][i]) for i in ix)+r'\\\midrule\endhead '+''.join(' & '.join(esc((row+['']*len(rs[0]))[i]) for i in ix)+r'\\ ' for row in rs[1:])+r'\bottomrule\end{longtable}\endgroup');
   continue
  block=re.sub(r'^\*([^*].*)\*$',r'\1',block)
  chunks.append(esc(block)+'\n\n')
 return '\n'.join(chunks)
(H/'pages/summary.tex').write_text(r'\chapter*{投资摘要}\addcontentsline{toc}{chapter}{投资摘要}'+texblocks(summary.split('## 投资摘要',1)[1],0),encoding='utf8')
for j,b in enumerate(chapters,1):(H/'pages'/f'ch{j:02}.tex').write_text(r'\chapter{'+titles[j-1]+r'}\label{chapter:'+str(j)+r'}'+texblocks(b,j),encoding='utf8')
(H/'pages/references.tex').write_text(r'\chapter*{主要参考资料}\addcontentsline{toc}{chapter}{主要参考资料}'+texblocks(refs.split('## 主要参考资料',1)[1],0),encoding='utf8')
(Q/'内容覆盖映射.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf8');(Q/'图表清单.json').write_text(json.dumps(images,ensure_ascii=False,indent=2),encoding='utf8')
print('chapters',len(chapters),'figures',len(images),'formal chars',len(md))
